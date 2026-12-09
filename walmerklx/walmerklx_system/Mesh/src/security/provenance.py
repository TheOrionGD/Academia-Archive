"""
Walmerklx — Real Provenance & Taint Propagation Engine
=======================================================

Segment 5 — REAL PROVENANCE AND TAINT PROPAGATION

Every external input entering the multi-agent mesh receives a provenance record.
Provenance records are causally chained: when Agent A passes information
to Agent B, B's record carries parent_prov_ids pointing back to A's record.
When B transforms the data, a new node is created in the lineage DAG.

Persistence architecture:
    - BaseProvenanceStore: Abstract interface defining provenance persistence contracts.
    - SqliteProvenanceStore: High-concurrency WAL-mode SQLite persistence.
    - MongoProvenanceStore: Production-grade MongoDB / DocumentDB adapter with indexing,
      connection pooling, and fail-closed configuration validation.
    - ProvenanceTracker: Main API coordinating in-memory hot cache, taint propagation,
      DIFC lattice tag evaluation, and backend persistence.

Source taxonomy (matches BDF Segment 5):
    USER            — direct human keyboard input
    WEB             — content fetched from a URL
    PDF             — content extracted from a PDF document
    MCP             — content returned by an MCP tool call
    RAG             — content retrieved from a vector/RAG index
    EXTERNAL_API    — content from an external REST API
    AGENT           — content produced by another agent node
    TOOL            — content produced by a local tool
    SYSTEM          — internal system-generated content

DIFC lattice:
    Integrity  (meet / minimum across lineage): LOW < MEDIUM < HIGH < CRITICAL
    Secrecy    (join / maximum across lineage): PUBLIC < INTERNAL < CONFIDENTIAL < RESTRICTED
"""

from __future__ import annotations

import abc
import hashlib
import json
import logging
import os
import re
import sqlite3
import threading
import time
import uuid
from dataclasses import asdict, dataclass, field, replace
from typing import Any, Dict, List, Optional, Set

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Recognised source types
# ---------------------------------------------------------------------------
VALID_SOURCE_TYPES: Set[str] = {
    "USER", "WEB", "PDF", "MCP", "RAG", "EXTERNAL_API", "AGENT", "TOOL", "SYSTEM",
}

# ---------------------------------------------------------------------------
# DIFC lattice helpers
# ---------------------------------------------------------------------------
_INTEGRITY_RANK: Dict[str, int] = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
_SECRECY_RANK:   Dict[str, int] = {"PUBLIC": 1, "INTERNAL": 2, "CONFIDENTIAL": 3, "RESTRICTED": 4}

_INTEGRITY_INV: Dict[int, str] = {v: k for k, v in _INTEGRITY_RANK.items()}
_SECRECY_INV:   Dict[int, str] = {v: k for k, v in _SECRECY_RANK.items()}


def _integrity_meet(a: str, b: str) -> str:
    """DIFC integrity: take the *lower* (more restrictive) value — meet (∧)."""
    return _INTEGRITY_INV[min(_INTEGRITY_RANK.get(a, 1), _INTEGRITY_RANK.get(b, 1))]


def _secrecy_join(a: str, b: str) -> str:
    """DIFC secrecy: take the *higher* (more restrictive) value — join (∨)."""
    return _SECRECY_INV[max(_SECRECY_RANK.get(a, 1), _SECRECY_RANK.get(b, 1))]


def _integrity_str_of(rank: int) -> str:
    return _INTEGRITY_INV.get(rank, "LOW")


def _secrecy_str_of(rank: int) -> str:
    return _SECRECY_INV.get(rank, "RESTRICTED")


# ---------------------------------------------------------------------------
# ProvenanceNode — single node in the lineage DAG
# ---------------------------------------------------------------------------
@dataclass
class ProvenanceNode:
    """Immutable record representing one data provenance event."""

    prov_id:         str            # globally unique, e.g. "prov_<hex>"
    parent_prov_ids: List[str]      # causal parents; [] for entry-point nodes
    source:          str            # source type taxonomy (VALID_SOURCE_TYPES)
    origin:          str            # human-readable origin label (URL, agent name, tool name …)
    agent:           str            # agent DID that generated / received this data
    timestamp:       float          # Unix epoch (seconds)
    data_hash:       str            # SHA-256 of the raw data (never store plaintext)
    taint_state:     str            # "CLEAN" | "TAINTED" | "PROPAGATED"
    integrity:       str            # DIFC integrity label at the time of creation
    secrecy:         str            # DIFC secrecy label at the time of creation

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), default=str)


def _hash_data(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8", errors="replace")).hexdigest()


def _sanitize_mongo_uri(uri: str) -> str:
    """Masks passwords and credentials from MongoDB connection URI for safe logging."""
    return re.sub(r":([^@]+)@", ":****@", uri)


# ---------------------------------------------------------------------------
# BaseProvenanceStore — Abstract Persistence Interface
# ---------------------------------------------------------------------------
class BaseProvenanceStore(abc.ABC):
    """Abstract persistence interface for data provenance DAG records."""

    @abc.abstractmethod
    def insert(self, node: ProvenanceNode) -> None:
        """Persists or replaces a provenance node."""
        raise NotImplementedError

    @abc.abstractmethod
    def update_taint(self, prov_id: str, taint_state: str) -> None:
        """Updates the taint state of an existing provenance node."""
        raise NotImplementedError

    @abc.abstractmethod
    def fetch(self, prov_id: str) -> Optional[ProvenanceNode]:
        """Fetches a single provenance node by its prov_id."""
        raise NotImplementedError

    @abc.abstractmethod
    def fetch_lineage(self, prov_id: str) -> List[ProvenanceNode]:
        """Returns the full causal ancestor chain for prov_id in chronological order."""
        raise NotImplementedError

    @abc.abstractmethod
    def fetch_by_agent(self, agent_id: str) -> List[ProvenanceNode]:
        """Returns all provenance records associated with a specific agent DID."""
        raise NotImplementedError

    @abc.abstractmethod
    def close(self) -> None:
        """Releases all database resources, pools, and handles."""
        pass


# ---------------------------------------------------------------------------
# SqliteProvenanceStore — SQLite implementation
# ---------------------------------------------------------------------------
_DB_LOCK = threading.Lock()

try:
    from mesh.db_utils import managed_connection, execute_with_retry
except ImportError:
    try:
        from ..mesh.db_utils import managed_connection, execute_with_retry
    except Exception:
        import contextlib

        @contextlib.contextmanager
        def managed_connection(db_path: str, timeout: float = 30.0, commit: bool = True):
            conn = sqlite3.connect(db_path, timeout=timeout)
            conn.execute("PRAGMA busy_timeout = 30000;")
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("PRAGMA synchronous = NORMAL;")
            try:
                yield conn
                if commit:
                    conn.commit()
            finally:
                conn.close()

        def execute_with_retry(op, **kwargs):
            return op()


class SqliteProvenanceStore(BaseProvenanceStore):
    """Thread-safe and process-resilient SQLite backend for provenance records."""

    def __init__(self, db_path: str = "walmerklx_provenance.db"):
        self._db_path = db_path
        self._init_db()

    def _init_db(self):
        def _do_init():
            with managed_connection(self._db_path, commit=True) as con:
                con.execute("""
                    CREATE TABLE IF NOT EXISTS provenance (
                        prov_id          TEXT PRIMARY KEY,
                        parent_prov_ids  TEXT NOT NULL,  -- JSON list
                        source           TEXT NOT NULL,
                        origin           TEXT NOT NULL,
                        agent            TEXT NOT NULL,
                        timestamp        REAL NOT NULL,
                        data_hash        TEXT NOT NULL,
                        taint_state      TEXT NOT NULL,
                        integrity        TEXT NOT NULL,
                        secrecy          TEXT NOT NULL
                    )
                """)
        execute_with_retry(_do_init, operation_name="provenance_init_db")

    def insert(self, node: ProvenanceNode) -> None:
        def _do_insert():
            with _DB_LOCK, managed_connection(self._db_path, commit=True) as con:
                con.execute(
                    """INSERT OR REPLACE INTO provenance
                       VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (
                        node.prov_id,
                        json.dumps(node.parent_prov_ids),
                        node.source,
                        node.origin,
                        node.agent,
                        node.timestamp,
                        node.data_hash,
                        node.taint_state,
                        node.integrity,
                        node.secrecy,
                    )
                )
        execute_with_retry(_do_insert, operation_name="provenance_insert")

    def update_taint(self, prov_id: str, taint_state: str) -> None:
        def _do_update():
            with _DB_LOCK, managed_connection(self._db_path, commit=True) as con:
                con.execute(
                    "UPDATE provenance SET taint_state=? WHERE prov_id=?",
                    (taint_state, prov_id)
                )
        execute_with_retry(_do_update, operation_name="provenance_update_taint")

    def fetch(self, prov_id: str) -> Optional[ProvenanceNode]:
        def _do_fetch():
            with _DB_LOCK, managed_connection(self._db_path, commit=False) as con:
                row = con.execute(
                    "SELECT * FROM provenance WHERE prov_id=?", (prov_id,)
                ).fetchone()
            if row is None:
                return None
            return ProvenanceNode(
                prov_id=row[0],
                parent_prov_ids=json.loads(row[1]),
                source=row[2],
                origin=row[3],
                agent=row[4],
                timestamp=row[5],
                data_hash=row[6],
                taint_state=row[7],
                integrity=row[8],
                secrecy=row[9],
            )
        return execute_with_retry(_do_fetch, operation_name="provenance_fetch")

    def fetch_lineage(self, prov_id: str) -> List[ProvenanceNode]:
        """Return the full ancestor chain for prov_id (BFS)."""
        visited: Set[str] = set()
        queue: List[str] = [prov_id]
        chain: List[ProvenanceNode] = []

        while queue:
            current_id = queue.pop(0)
            if current_id in visited:
                continue
            visited.add(current_id)
            node = self.fetch(current_id)
            if node:
                chain.append(node)
                for parent_id in node.parent_prov_ids:
                    if parent_id not in visited:
                        queue.append(parent_id)

        chain.sort(key=lambda n: n.timestamp)
        return chain

    def fetch_by_agent(self, agent_id: str) -> List[ProvenanceNode]:
        def _do_fetch():
            with _DB_LOCK, managed_connection(self._db_path, commit=False) as con:
                rows = con.execute(
                    "SELECT * FROM provenance WHERE agent=? ORDER BY timestamp",
                    (agent_id,)
                ).fetchall()
            return [
                ProvenanceNode(
                    prov_id=r[0], parent_prov_ids=json.loads(r[1]),
                    source=r[2], origin=r[3], agent=r[4], timestamp=r[5],
                    data_hash=r[6], taint_state=r[7], integrity=r[8], secrecy=r[9],
                )
                for r in rows
            ]
        return execute_with_retry(_do_fetch, operation_name="provenance_fetch_by_agent")

    def close(self) -> None:
        pass


# Backwards compatibility alias
ProvenanceStore = SqliteProvenanceStore


# ---------------------------------------------------------------------------
# MongoProvenanceStore — Production MongoDB Adapter
# ---------------------------------------------------------------------------
class MongoProvenanceStore(BaseProvenanceStore):
    """
    Production-grade MongoDB / DocumentDB adapter for data provenance DAG records.
    Provides indexing, connection pooling, and strict schema validation.
    """

    def __init__(
        self,
        mongo_uri: Optional[str] = None,
        db_name: str = "walmerklx",
        collection_name: str = "provenance",
        client: Optional[Any] = None,
        server_selection_timeout_ms: int = 3000,
    ):
        self.mongo_uri = (
            mongo_uri
            or os.getenv("MONGODB_URI")
            or os.getenv("MONGO_URI")
            or "mongodb://localhost:27017"
        )
        self.db_name = os.getenv("MONGODB_DB") or db_name
        self.collection_name = collection_name
        self._server_timeout = server_selection_timeout_ms

        if client is not None:
            self.client = client
        else:
            try:
                import pymongo
            except ImportError as err:
                raise RuntimeError(
                    "pymongo library is required for MongoProvenanceStore. Run: pip install pymongo"
                ) from err

            # URI scheme validation
            if not self.mongo_uri.startswith(("mongodb://", "mongodb+srv://")):
                raise ValueError(
                    f"Invalid MongoDB URI scheme. Must start with 'mongodb://' or 'mongodb+srv://'. Got: {_sanitize_mongo_uri(self.mongo_uri)}"
                )

            sanitized = _sanitize_mongo_uri(self.mongo_uri)
            logger.info(f"[MongoProvenanceStore] Connecting to MongoDB at {sanitized} (db={self.db_name})...")

            try:
                self.client = pymongo.MongoClient(
                    self.mongo_uri,
                    serverSelectionTimeoutMS=self._server_timeout,
                    connectTimeoutMS=self._server_timeout,
                )
                # Verify active connectivity
                self.client.admin.command("ping")
                logger.info(f"[MongoProvenanceStore] Successfully connected to MongoDB database '{self.db_name}'.")
            except Exception as conn_err:
                sanitized = _sanitize_mongo_uri(self.mongo_uri)
                raise RuntimeError(
                    f"Failed to connect to MongoDB at {sanitized}: {conn_err}"
                ) from conn_err

        self.db = self.client[self.db_name]
        self.collection = self.db[self.collection_name]
        self._ensure_indexes()

    def _ensure_indexes(self) -> None:
        """Creates required uniqueness constraints and performance indexes."""
        try:
            self.collection.create_index("prov_id", unique=True)
            self.collection.create_index("agent")
            self.collection.create_index("timestamp")
            self.collection.create_index("parent_prov_ids")
            self.collection.create_index([("agent", 1), ("timestamp", 1)])
            logger.info("[MongoProvenanceStore] Indexes verified on provenance collection.")
        except Exception as idx_err:
            logger.warning(f"[MongoProvenanceStore] Index creation warning: {idx_err}")

    def insert(self, node: ProvenanceNode) -> None:
        doc = node.to_dict()
        doc["_id"] = node.prov_id  # Use prov_id as primary MongoDB document identifier
        try:
            self.collection.replace_one({"prov_id": node.prov_id}, doc, upsert=True)
        except Exception as e:
            logger.error(f"[MongoProvenanceStore] Insert failed for node {node.prov_id}: {e}")
            raise

    def update_taint(self, prov_id: str, taint_state: str) -> None:
        try:
            res = self.collection.update_one(
                {"prov_id": prov_id},
                {"$set": {"taint_state": taint_state}}
            )
            if res.matched_count == 0:
                logger.warning(f"[MongoProvenanceStore] Taint update for non-existent node: {prov_id}")
        except Exception as e:
            logger.error(f"[MongoProvenanceStore] Update taint failed for node {prov_id}: {e}")
            raise

    def _doc_to_node(self, doc: dict) -> ProvenanceNode:
        return ProvenanceNode(
            prov_id=doc["prov_id"],
            parent_prov_ids=list(doc.get("parent_prov_ids") or []),
            source=doc["source"],
            origin=doc["origin"],
            agent=doc["agent"],
            timestamp=float(doc["timestamp"]),
            data_hash=doc["data_hash"],
            taint_state=doc["taint_state"],
            integrity=doc["integrity"],
            secrecy=doc["secrecy"],
        )

    def fetch(self, prov_id: str) -> Optional[ProvenanceNode]:
        try:
            doc = self.collection.find_one({"prov_id": prov_id})
            if doc is None:
                return None
            return self._doc_to_node(doc)
        except Exception as e:
            logger.error(f"[MongoProvenanceStore] Fetch failed for node {prov_id}: {e}")
            raise

    def fetch_lineage(self, prov_id: str) -> List[ProvenanceNode]:
        """BFS ancestor graph traversal for lineage reconstruction."""
        visited: Set[str] = set()
        queue: List[str] = [prov_id]
        chain: List[ProvenanceNode] = []

        while queue:
            current_id = queue.pop(0)
            if current_id in visited:
                continue
            visited.add(current_id)
            node = self.fetch(current_id)
            if node:
                chain.append(node)
                for parent_id in node.parent_prov_ids:
                    if parent_id not in visited:
                        queue.append(parent_id)

        chain.sort(key=lambda n: n.timestamp)
        return chain

    def fetch_by_agent(self, agent_id: str) -> List[ProvenanceNode]:
        try:
            cursor = self.collection.find({"agent": agent_id}).sort("timestamp", 1)
            return [self._doc_to_node(doc) for doc in cursor]
        except Exception as e:
            logger.error(f"[MongoProvenanceStore] Fetch by agent failed for {agent_id}: {e}")
            raise

    def close(self) -> None:
        try:
            if hasattr(self.client, "close"):
                self.client.close()
                logger.info("[MongoProvenanceStore] MongoDB connection closed.")
        except Exception as e:
            logger.warning(f"[MongoProvenanceStore] Error closing MongoDB connection: {e}")


# ---------------------------------------------------------------------------
# ProvenanceTracker — Main API
# ---------------------------------------------------------------------------
class ProvenanceTracker:
    """
    Real provenance lineage engine.

    Tracks every data input entering Trifecta, propagates taint when one
    agent passes data to another, and exposes the full causal chain so that
    Mesh can evaluate the origin of any request payload at intercept time.
    """

    def __init__(
        self,
        db_path: str = "walmerklx_provenance.db",
        store: Optional[BaseProvenanceStore] = None,
        backend: Optional[str] = None,
        mongo_uri: Optional[str] = None,
        mongo_db: str = "walmerklx",
    ):
        if store is not None:
            self._store = store
            self.backend = "custom"
        else:
            resolved_backend = (
                backend
                or os.getenv("PROVENANCE_BACKEND")
                or os.getenv("WALMERKLX_PROVENANCE_BACKEND")
                or "sqlite"
            ).lower().strip()

            self.backend = resolved_backend

            if resolved_backend == "mongodb":
                self._store = MongoProvenanceStore(
                    mongo_uri=mongo_uri,
                    db_name=mongo_db,
                )
            elif resolved_backend == "sqlite":
                self._store = SqliteProvenanceStore(db_path=db_path)
            else:
                raise ValueError(
                    f"Unsupported provenance backend: '{resolved_backend}'. Supported: 'sqlite', 'mongodb'."
                )

        # In-memory index: prov_id → ProvenanceNode (for hot-path speed)
        self._nodes: Dict[str, ProvenanceNode] = {}
        # agent_id → set of active prov_ids (the current taint state of each agent)
        self._agent_taint: Dict[str, Set[str]] = {}
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Core registration
    # ------------------------------------------------------------------

    def register_input(
        self,
        agent_id: str,
        source_type: str,
        data: str,
        integrity: str,
        secrecy: str,
        parent_records: Optional[List[str]] = None,
        origin: Optional[str] = None,
    ) -> str:
        """
        Register a new data provenance record.

        When parent_records is provided, this node inherits the strictest
        DIFC labels from all ancestors (meet on integrity, join on secrecy).
        The resulting taint_state is set to PROPAGATED if any parent is
        TAINTED or PROPAGATED; otherwise CLEAN.

        Returns:
            prov_id of the new record.
        """
        source_type = source_type.upper()
        if source_type not in VALID_SOURCE_TYPES:
            logger.warning(
                "[Provenance] Unknown source_type '%s' — defaulting to SYSTEM.", source_type
            )
            source_type = "SYSTEM"

        parent_ids: List[str] = list(parent_records or [])

        # Resolve effective DIFC labels by folding in all parent labels
        eff_integrity = integrity
        eff_secrecy = secrecy
        taint = "CLEAN"

        with self._lock:
            for p_id in parent_ids:
                parent_node = self._nodes.get(p_id) or self._store.fetch(p_id)
                if parent_node:
                    eff_integrity = _integrity_meet(eff_integrity, parent_node.integrity)
                    eff_secrecy = _secrecy_join(eff_secrecy, parent_node.secrecy)
                    if parent_node.taint_state in ("TAINTED", "PROPAGATED"):
                        taint = "PROPAGATED"

        _EXTERNAL_LOW_INTEGRITY = {"WEB", "PDF", "EXTERNAL_API"}
        if source_type in _EXTERNAL_LOW_INTEGRITY:
            eff_integrity = _integrity_meet(eff_integrity, "LOW")
            if taint == "CLEAN":
                taint = "TAINTED"

        prov_id = f"prov_{uuid.uuid4().hex}"
        origin_label = origin or source_type

        node = ProvenanceNode(
            prov_id=prov_id,
            parent_prov_ids=parent_ids,
            source=source_type,
            origin=origin_label,
            agent=agent_id,
            timestamp=time.time(),
            data_hash=_hash_data(data),
            taint_state=taint,
            integrity=eff_integrity,
            secrecy=eff_secrecy,
        )

        with self._lock:
            self._nodes[prov_id] = node
            if agent_id not in self._agent_taint:
                self._agent_taint[agent_id] = set()
            self._agent_taint[agent_id].add(prov_id)

        self._store.insert(node)

        logger.info(
            "[Provenance] Registered %s | source=%s origin=%s agent=%s "
            "integrity=%s secrecy=%s taint=%s parents=%s (backend=%s)",
            prov_id, source_type, origin_label, agent_id,
            eff_integrity, eff_secrecy, taint, parent_ids, self.backend
        )
        return prov_id

    # ------------------------------------------------------------------
    # Lineage propagation
    # ------------------------------------------------------------------

    def propagate(
        self,
        source_agent_id: str,
        target_agent_id: str,
        transform_description: str = "data_transfer",
        data: str = "",
    ) -> Optional[str]:
        """
        Record that source_agent passed data to target_agent.
        """
        with self._lock:
            source_taints = set(self._agent_taint.get(source_agent_id, set()))

        if not source_taints:
            logger.debug(
                "[Provenance] propagate: no provenance found for source agent '%s'",
                source_agent_id,
            )
            return None

        new_prov_id = self.register_input(
            agent_id=target_agent_id,
            source_type="AGENT",
            data=data or transform_description,
            integrity="MEDIUM",
            secrecy="CONFIDENTIAL",
            parent_records=list(source_taints),
            origin=f"{source_agent_id}→{target_agent_id}:{transform_description}",
        )

        with self._lock:
            if target_agent_id not in self._agent_taint:
                self._agent_taint[target_agent_id] = set()
            self._agent_taint[target_agent_id].update(source_taints)
            self._agent_taint[target_agent_id].add(new_prov_id)

        return new_prov_id

    def mark_tainted(self, prov_id: str):
        """Explicitly mark a node as TAINTED (e.g. after injection detection)."""
        with self._lock:
            if prov_id in self._nodes:
                node = self._nodes[prov_id]
                updated = replace(node, taint_state="TAINTED")
                self._nodes[prov_id] = updated
        self._store.update_taint(prov_id, "TAINTED")
        logger.warning("[Provenance] Node %s explicitly marked TAINTED.", prov_id)

    # ------------------------------------------------------------------
    # DIFC lattice evaluation
    # ------------------------------------------------------------------

    def get_effective_lattice_tags(self, agent_id: str) -> Dict[str, str]:
        """
        Calculate effective DIFC integrity and secrecy for an agent.
        """
        with self._lock:
            prov_ids = set(self._agent_taint.get(agent_id, set()))

        if not prov_ids:
            return {"integrity": "LOW", "secrecy": "RESTRICTED"}

        min_int = 4   # CRITICAL
        max_sec = 1   # PUBLIC

        for p_id in prov_ids:
            with self._lock:
                node = self._nodes.get(p_id)
            if node is None:
                node = self._store.fetch(p_id)
            if node:
                i_val = _INTEGRITY_RANK.get(node.integrity, 1)
                s_val = _SECRECY_RANK.get(node.secrecy, 1)
                if i_val < min_int:
                    min_int = i_val
                if s_val > max_sec:
                    max_sec = s_val

        return {
            "integrity": _integrity_str_of(min_int),
            "secrecy":   _secrecy_str_of(max_sec),
        }

    def get_taint_state(self, agent_id: str) -> str:
        """
        Return the aggregate taint state for an agent:
        TAINTED if any active prov record is TAINTED or PROPAGATED,
        CLEAN otherwise.
        """
        with self._lock:
            prov_ids = set(self._agent_taint.get(agent_id, set()))

        for p_id in prov_ids:
            with self._lock:
                node = self._nodes.get(p_id)
            if node is None:
                node = self._store.fetch(p_id)
            if node and node.taint_state in ("TAINTED", "PROPAGATED"):
                return "TAINTED"
        return "CLEAN"

    # ------------------------------------------------------------------
    # Lineage / trace API
    # ------------------------------------------------------------------

    def get_node(self, prov_id: str) -> Optional[ProvenanceNode]:
        """Return a single provenance node by ID."""
        with self._lock:
            node = self._nodes.get(prov_id)
        return node or self._store.fetch(prov_id)

    def get_lineage(self, prov_id: str) -> List[ProvenanceNode]:
        """
        Return the full causal ancestor chain for prov_id.
        Sorted chronologically (oldest first → most recent last).
        """
        chain: List[ProvenanceNode] = []
        visited: Set[str] = set()
        queue: List[str] = [prov_id]

        while queue:
            current_id = queue.pop(0)
            if current_id in visited:
                continue
            visited.add(current_id)
            with self._lock:
                node = self._nodes.get(current_id)
            if node is None:
                node = self._store.fetch(current_id)
            if node:
                chain.append(node)
                for parent_id in node.parent_prov_ids:
                    if parent_id not in visited:
                        queue.append(parent_id)

        chain.sort(key=lambda n: n.timestamp)
        return chain

    def build_trace_report(self, prov_id: str) -> dict:
        """Build a structured trace report for docs/provenance-flow.md generation."""
        chain = self.get_lineage(prov_id)
        if not chain:
            return {"error": f"No provenance found for {prov_id}"}

        final = self.get_node(prov_id)

        min_int = 4
        max_sec = 1
        aggregate_taint = "CLEAN"
        for node in chain:
            i = _INTEGRITY_RANK.get(node.integrity, 1)
            s = _SECRECY_RANK.get(node.secrecy, 1)
            if i < min_int:
                min_int = i
            if s > max_sec:
                max_sec = s
            if node.taint_state in ("TAINTED", "PROPAGATED"):
                aggregate_taint = "TAINTED"

        return {
            "root_node":  chain[0].to_dict() if chain else None,
            "final_node": final.to_dict() if final else None,
            "lineage":    [n.to_dict() for n in chain],
            "hop_count":  len(chain),
            "aggregate": {
                "taint":     aggregate_taint,
                "integrity": _integrity_str_of(min_int),
                "secrecy":   _secrecy_str_of(max_sec),
            },
        }

    def get_agent_provenance_summary(self, agent_id: str) -> dict:
        """Return a summary of all provenance nodes held by an agent."""
        with self._lock:
            prov_ids = list(self._agent_taint.get(agent_id, set()))
        nodes = []
        for p_id in prov_ids:
            node = self.get_node(p_id)
            if node:
                nodes.append(node.to_dict())
        nodes.sort(key=lambda n: n["timestamp"])
        return {
            "agent_id":   agent_id,
            "node_count": len(nodes),
            "taint":      self.get_taint_state(agent_id),
            "lattice":    self.get_effective_lattice_tags(agent_id),
            "nodes":      nodes,
        }

    def close(self) -> None:
        """Releases underlying store resources."""
        if hasattr(self._store, "close"):
            self._store.close()
