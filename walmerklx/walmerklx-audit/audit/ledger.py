"""Production-grade append-only SQLite audit ledger with hash chaining, DAG links,
signed Merkle batches, external anchoring, WORM archival, retention & legal holds.
"""

from __future__ import annotations

import json
import os
import sqlite3
import threading
import time
import urllib.parse
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .clock_sync import ClockSyncChecker, ClockSyncStatus
from .merkle import (
    GENESIS_PREV_HASH,
    build_merkle_proof,
    canonical_json_bytes,
    compute_chain_hash,
    compute_merkle_root,
    verify_merkle_proof,
    xor_hex_hashes,
)
from .signing import BatchSigner, Ed25519BatchSigner, verify_batch_signature
from .storage import (
    ExternalAnchorSink,
    FileSystemAnchorSink,
    ImmutableObjectStore,
    LocalWORMObjectStore,
)


class AuditRetentionError(RuntimeError):
    """Raised when an operation violates a retention lock."""


class LegalHoldError(RuntimeError):
    """Raised when an operation violates an active legal hold."""


def _utc_iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


def _sqlite_ro_uri(db_path: str) -> str:
    abs_path = os.path.abspath(db_path).replace("\\", "/")
    if len(abs_path) >= 2 and abs_path[1] == ":":
        encoded = "/" + urllib.parse.quote(abs_path, safe="/:")
    else:
        encoded = urllib.parse.quote(abs_path, safe="/:")
    return f"file:{encoded}?mode=ro"


class AuditLedger:
    """Append-only cryptographic audit ledger with strict DB-level immutability."""

    def __init__(
        self,
        db_path: str,
        *,
        signer: Optional[BatchSigner] = None,
        anchor_sink: Optional[ExternalAnchorSink] = None,
        worm_store: Optional[ImmutableObjectStore] = None,
        clock_checker: Optional[ClockSyncChecker] = None,
        auto_anchor_batch_size: int = 0,
    ) -> None:
        self.db_path = os.path.abspath(db_path)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._write_lock = threading.RLock()

        base_dir = os.path.dirname(self.db_path)
        self.signer: BatchSigner = signer or Ed25519BatchSigner(
            key_path=os.path.join(base_dir, "audit_signing_ed25519.pem")
        )
        self.anchor_sink: ExternalAnchorSink = anchor_sink or FileSystemAnchorSink(
            os.getenv("WALMERKLX_AUDIT_ANCHOR_DIR", os.path.join(base_dir, "anchors"))
        )
        self.worm_store: ImmutableObjectStore = worm_store or LocalWORMObjectStore(
            os.getenv("WALMERKLX_AUDIT_WORM_DIR", os.path.join(base_dir, "worm"))
        )
        self.clock_checker: ClockSyncChecker = clock_checker or ClockSyncChecker()
        self.auto_anchor_batch_size = int(auto_anchor_batch_size)

        self._init_schema()

    def _connect_writer(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 30000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = FULL;")
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _connect_reader(self) -> sqlite3.Connection:
        # Enforces read-only access at the SQLite driver layer.
        conn = sqlite3.connect(_sqlite_ro_uri(self.db_path), uri=True, timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 30000;")
        conn.execute("PRAGMA query_only = ON;")
        return conn

    def _init_schema(self) -> None:
        with self._write_lock:
            conn = self._connect_writer()
            try:
                conn.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS audit_events (
                        seq INTEGER NOT NULL,
                        event_id TEXT PRIMARY KEY,
                        tenant_id TEXT NOT NULL,
                        request_id TEXT,
                        event_type TEXT NOT NULL,
                        action TEXT,
                        summary TEXT,
                        resource TEXT,
                        source TEXT,
                        destination TEXT,
                        agent_id TEXT NOT NULL,
                        agent_role TEXT,
                        workload_id TEXT,
                        actor TEXT NOT NULL,
                        initiator_json TEXT NOT NULL,
                        policy_id TEXT,
                        policy_version TEXT,
                        policy_decision TEXT,
                        policy_reason TEXT,
                        tools_called_json TEXT NOT NULL,
                        model_json TEXT NOT NULL,
                        data_exposed_json TEXT NOT NULL,
                        human_approval_json TEXT NOT NULL,
                        outcome_json TEXT NOT NULL,
                        parent_nodes_json TEXT NOT NULL,
                        parent_hashes_xor TEXT NOT NULL,
                        payload_json TEXT NOT NULL,
                        timestamp REAL NOT NULL,
                        timestamp_iso TEXT NOT NULL,
                        monotonic_ns INTEGER NOT NULL,
                        clock_skew_ms REAL NOT NULL,
                        prev_hash TEXT NOT NULL,
                        hash TEXT NOT NULL,
                        UNIQUE(tenant_id, seq)
                    );

                    CREATE INDEX IF NOT EXISTS idx_audit_events_tenant_seq
                        ON audit_events (tenant_id, seq);
                    CREATE INDEX IF NOT EXISTS idx_audit_events_tenant_request
                        ON audit_events (tenant_id, request_id, seq);
                    CREATE INDEX IF NOT EXISTS idx_audit_events_tenant_time
                        ON audit_events (tenant_id, timestamp);

                    CREATE TABLE IF NOT EXISTS audit_batches (
                        batch_id TEXT PRIMARY KEY,
                        tenant_id TEXT NOT NULL,
                        start_seq INTEGER NOT NULL,
                        end_seq INTEGER NOT NULL,
                        event_count INTEGER NOT NULL,
                        merkle_root TEXT NOT NULL,
                        first_hash TEXT NOT NULL,
                        last_hash TEXT NOT NULL,
                        manifest_json TEXT NOT NULL,
                        signature_alg TEXT NOT NULL,
                        key_id TEXT NOT NULL,
                        signature_b64 TEXT NOT NULL,
                        public_key_pem TEXT NOT NULL,
                        worm_object_key TEXT,
                        worm_sha256 TEXT,
                        created_at REAL NOT NULL,
                        created_at_iso TEXT NOT NULL
                    );

                    CREATE INDEX IF NOT EXISTS idx_audit_batches_tenant
                        ON audit_batches (tenant_id, start_seq, end_seq);

                    CREATE TABLE IF NOT EXISTS merkle_anchors (
                        anchor_id TEXT PRIMARY KEY,
                        tenant_id TEXT NOT NULL,
                        batch_id TEXT NOT NULL,
                        merkle_root TEXT NOT NULL,
                        sink_type TEXT NOT NULL,
                        destination TEXT NOT NULL,
                        external_ref TEXT NOT NULL,
                        checksum_sha256 TEXT NOT NULL,
                        receipt_json TEXT NOT NULL,
                        anchored_at REAL NOT NULL,
                        anchored_at_iso TEXT NOT NULL,
                        FOREIGN KEY (batch_id) REFERENCES audit_batches(batch_id)
                    );

                    CREATE TABLE IF NOT EXISTS retention_policies (
                        tenant_id TEXT PRIMARY KEY,
                        retention_days INTEGER NOT NULL CHECK (retention_days >= 1),
                        mode TEXT NOT NULL CHECK (mode IN ('COMPLIANCE', 'GOVERNANCE')),
                        auto_archive_worm INTEGER NOT NULL DEFAULT 1,
                        updated_by TEXT NOT NULL,
                        updated_at REAL NOT NULL,
                        updated_at_iso TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS legal_holds (
                        hold_id TEXT PRIMARY KEY,
                        tenant_id TEXT NOT NULL,
                        reason TEXT NOT NULL,
                        case_ref TEXT,
                        scope_type TEXT NOT NULL CHECK (scope_type IN ('all', 'event_id', 'request_id', 'agent_id')),
                        scope_value TEXT,
                        active INTEGER NOT NULL DEFAULT 1,
                        created_by TEXT NOT NULL,
                        created_at REAL NOT NULL,
                        created_at_iso TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS legal_hold_events (
                        hold_event_id TEXT PRIMARY KEY,
                        hold_id TEXT NOT NULL,
                        tenant_id TEXT NOT NULL,
                        action TEXT NOT NULL CHECK (action IN ('CREATED', 'RELEASED')),
                        actor TEXT NOT NULL,
                        reason TEXT,
                        recorded_at REAL NOT NULL,
                        recorded_at_iso TEXT NOT NULL,
                        FOREIGN KEY (hold_id) REFERENCES legal_holds(hold_id)
                    );

                    -- Append-only enforcement at the storage engine layer: NO UPDATE / NO DELETE.
                    CREATE TRIGGER IF NOT EXISTS trg_audit_events_no_update
                    BEFORE UPDATE ON audit_events
                    BEGIN
                        SELECT RAISE(ABORT, 'audit_events is strictly append-only: UPDATE prohibited');
                    END;

                    CREATE TRIGGER IF NOT EXISTS trg_audit_events_no_delete
                    BEFORE DELETE ON audit_events
                    BEGIN
                        SELECT RAISE(ABORT, 'audit_events is strictly append-only: DELETE prohibited');
                    END;

                    CREATE TRIGGER IF NOT EXISTS trg_audit_batches_no_update
                    BEFORE UPDATE ON audit_batches
                    BEGIN
                        SELECT RAISE(ABORT, 'audit_batches is strictly append-only: UPDATE prohibited');
                    END;

                    CREATE TRIGGER IF NOT EXISTS trg_audit_batches_no_delete
                    BEFORE DELETE ON audit_batches
                    BEGIN
                        SELECT RAISE(ABORT, 'audit_batches is strictly append-only: DELETE prohibited');
                    END;

                    CREATE TRIGGER IF NOT EXISTS trg_merkle_anchors_no_update
                    BEFORE UPDATE ON merkle_anchors
                    BEGIN
                        SELECT RAISE(ABORT, 'merkle_anchors is strictly append-only: UPDATE prohibited');
                    END;

                    CREATE TRIGGER IF NOT EXISTS trg_merkle_anchors_no_delete
                    BEFORE DELETE ON merkle_anchors
                    BEGIN
                        SELECT RAISE(ABORT, 'merkle_anchors is strictly append-only: DELETE prohibited');
                    END;

                    CREATE TRIGGER IF NOT EXISTS trg_legal_hold_events_no_update
                    BEFORE UPDATE ON legal_hold_events
                    BEGIN
                        SELECT RAISE(ABORT, 'legal_hold_events is strictly append-only: UPDATE prohibited');
                    END;

                    CREATE TRIGGER IF NOT EXISTS trg_legal_hold_events_no_delete
                    BEFORE DELETE ON legal_hold_events
                    BEGIN
                        SELECT RAISE(ABORT, 'legal_hold_events is strictly append-only: DELETE prohibited');
                    END;

                    CREATE TRIGGER IF NOT EXISTS trg_legal_holds_no_delete
                    BEFORE DELETE ON legal_holds
                    BEGIN
                        SELECT RAISE(ABORT, 'legal_holds records cannot be deleted; record a release instead');
                    END;
                    """
                )
                conn.commit()
            finally:
                conn.close()

    def _row_to_event(self, row: sqlite3.Row) -> Dict[str, Any]:
        return {
            "seq": row["seq"],
            "event_id": row["event_id"],
            "tenant_id": row["tenant_id"],
            "request_id": row["request_id"],
            "event_type": row["event_type"],
            "action": row["action"],
            "summary": row["summary"],
            "resource": row["resource"],
            "source": row["source"],
            "destination": row["destination"],
            "agent_id": row["agent_id"],
            "agent_role": row["agent_role"],
            "workload_id": row["workload_id"],
            "actor": row["actor"],
            "initiator": json.loads(row["initiator_json"]),
            "policy_id": row["policy_id"],
            "policy_version": row["policy_version"],
            "policy_decision": row["policy_decision"],
            "policy_reason": row["policy_reason"],
            "tools_called": json.loads(row["tools_called_json"]),
            "model": json.loads(row["model_json"]),
            "data_exposed": json.loads(row["data_exposed_json"]),
            "human_approval": json.loads(row["human_approval_json"]),
            "outcome": json.loads(row["outcome_json"]),
            "parent_nodes": json.loads(row["parent_nodes_json"]),
            "parent_hashes_xor": row["parent_hashes_xor"],
            "payload": json.loads(row["payload_json"]),
            "timestamp": row["timestamp"],
            "timestamp_iso": row["timestamp_iso"],
            "monotonic_ns": row["monotonic_ns"],
            "clock_skew_ms": row["clock_skew_ms"],
            "prev_hash": row["prev_hash"],
            "hash": row["hash"],
        }

    def _canonical_body_from_event(self, ev: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "seq": ev["seq"],
            "event_id": ev["event_id"],
            "tenant_id": ev["tenant_id"],
            "request_id": ev["request_id"],
            "event_type": ev["event_type"],
            "action": ev["action"],
            "summary": ev["summary"],
            "resource": ev["resource"],
            "source": ev["source"],
            "destination": ev["destination"],
            "agent_id": ev["agent_id"],
            "agent_role": ev["agent_role"],
            "workload_id": ev["workload_id"],
            "actor": ev["actor"],
            "initiator": ev["initiator"],
            "policy_id": ev["policy_id"],
            "policy_version": ev["policy_version"],
            "policy_decision": ev["policy_decision"],
            "policy_reason": ev["policy_reason"],
            "tools_called": ev["tools_called"],
            "model": ev["model"],
            "data_exposed": ev["data_exposed"],
            "human_approval": ev["human_approval"],
            "outcome": ev["outcome"],
            "parent_nodes": ev["parent_nodes"],
            "payload": ev["payload"],
            "timestamp": ev["timestamp"],
            "timestamp_iso": ev["timestamp_iso"],
            "monotonic_ns": ev["monotonic_ns"],
            "clock_skew_ms": ev["clock_skew_ms"],
            "prev_hash": ev["prev_hash"],
        }

    def append_event(
        self,
        *,
        tenant_id: str,
        event_type: str,
        agent_id: str,
        actor: str,
        payload: Optional[Dict[str, Any]] = None,
        request_id: Optional[str] = None,
        action: Optional[str] = None,
        summary: Optional[str] = None,
        resource: Optional[str] = None,
        source: Optional[str] = None,
        destination: Optional[str] = None,
        agent_role: Optional[str] = None,
        workload_id: Optional[str] = None,
        initiator: Optional[Dict[str, Any]] = None,
        policy_id: Optional[str] = None,
        policy_version: Optional[str] = None,
        policy_decision: Optional[str] = None,
        policy_reason: Optional[str] = None,
        tools_called: Optional[List[Dict[str, Any]]] = None,
        model: Optional[Dict[str, Any]] = None,
        data_exposed: Optional[Dict[str, Any]] = None,
        human_approval: Optional[Dict[str, Any]] = None,
        outcome: Optional[Dict[str, Any]] = None,
        parent_nodes: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Append a single immutable hash-chained event to the tenant ledger."""
        should_auto_seal = False
        with self._write_lock:
            conn = self._connect_writer()
            try:
                conn.execute("BEGIN IMMEDIATE;")
                cur = conn.execute(
                    "SELECT seq, hash, timestamp FROM audit_events WHERE tenant_id = ? ORDER BY seq DESC LIMIT 1",
                    (tenant_id,),
                )
                last_row = cur.fetchone()
                if last_row:
                    seq = int(last_row["seq"]) + 1
                    prev_hash = str(last_row["hash"])
                    last_ts = float(last_row["timestamp"])
                else:
                    seq = 1
                    prev_hash = GENESIS_PREV_HASH
                    last_ts = None

                clock = self.clock_checker.check(last_event_timestamp=last_ts)
                now = clock.wall_time
                # Preserve strict monotonic timestamp ordering within a tenant even on minor NTP slew.
                if last_ts is not None and now < last_ts:
                    now = last_ts
                now_iso = _utc_iso(now)

                p_nodes = list(parent_nodes or [])
                parent_hashes: List[str] = []
                for pid in p_nodes:
                    prow = conn.execute(
                        "SELECT hash FROM audit_events WHERE event_id = ? AND tenant_id = ?",
                        (pid, tenant_id),
                    ).fetchone()
                    if not prow:
                        raise ValueError(f"Parent node '{pid}' not found in tenant '{tenant_id}'.")
                    parent_hashes.append(str(prow["hash"]))
                parent_xor = xor_hex_hashes(parent_hashes)

                event_id = f"evt_{uuid.uuid4().hex}"
                body = {
                    "seq": seq,
                    "event_id": event_id,
                    "tenant_id": tenant_id,
                    "request_id": request_id,
                    "event_type": event_type,
                    "action": action,
                    "summary": summary,
                    "resource": resource,
                    "source": source,
                    "destination": destination,
                    "agent_id": agent_id,
                    "agent_role": agent_role,
                    "workload_id": workload_id,
                    "actor": actor,
                    "initiator": dict(initiator or {"user_id": actor}),
                    "policy_id": policy_id,
                    "policy_version": policy_version,
                    "policy_decision": policy_decision,
                    "policy_reason": policy_reason,
                    "tools_called": list(tools_called or []),
                    "model": dict(model or {}),
                    "data_exposed": dict(data_exposed or {}),
                    "human_approval": dict(human_approval or {"required": False, "approved": None}),
                    "outcome": dict(outcome or {"status": "RECORDED"}),
                    "parent_nodes": p_nodes,
                    "payload": dict(payload or {}),
                    "timestamp": now,
                    "timestamp_iso": now_iso,
                    "monotonic_ns": clock.monotonic_ns,
                    "clock_skew_ms": clock.backward_jump_ms if clock.backward_jump_ms > 0 else clock.local_drift_ms,
                    "prev_hash": prev_hash,
                }
                event_hash = compute_chain_hash(prev_hash, body, parent_xor)

                conn.execute(
                    """
                    INSERT INTO audit_events (
                        seq, event_id, tenant_id, request_id, event_type, action, summary,
                        resource, source, destination, agent_id, agent_role, workload_id,
                        actor, initiator_json, policy_id, policy_version, policy_decision,
                        policy_reason, tools_called_json, model_json, data_exposed_json,
                        human_approval_json, outcome_json, parent_nodes_json,
                        parent_hashes_xor, payload_json, timestamp, timestamp_iso,
                        monotonic_ns, clock_skew_ms, prev_hash, hash
                    ) VALUES (
                        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                    )
                    """,
                    (
                        body["seq"],
                        body["event_id"],
                        body["tenant_id"],
                        body["request_id"],
                        body["event_type"],
                        body["action"],
                        body["summary"],
                        body["resource"],
                        body["source"],
                        body["destination"],
                        body["agent_id"],
                        body["agent_role"],
                        body["workload_id"],
                        body["actor"],
                        json.dumps(body["initiator"], sort_keys=True),
                        body["policy_id"],
                        body["policy_version"],
                        body["policy_decision"],
                        body["policy_reason"],
                        json.dumps(body["tools_called"], sort_keys=True),
                        json.dumps(body["model"], sort_keys=True),
                        json.dumps(body["data_exposed"], sort_keys=True),
                        json.dumps(body["human_approval"], sort_keys=True),
                        json.dumps(body["outcome"], sort_keys=True),
                        json.dumps(body["parent_nodes"]),
                        parent_xor,
                        json.dumps(body["payload"], sort_keys=True),
                        body["timestamp"],
                        body["timestamp_iso"],
                        body["monotonic_ns"],
                        body["clock_skew_ms"],
                        body["prev_hash"],
                        event_hash,
                    ),
                )
                conn.commit()
                if self.auto_anchor_batch_size > 0:
                    last_batch = conn.execute(
                        "SELECT COALESCE(MAX(end_seq), 0) AS max_seq FROM audit_batches WHERE tenant_id = ?",
                        (tenant_id,),
                    ).fetchone()
                    unsealed = seq - int(last_batch["max_seq"])
                    should_auto_seal = unsealed >= self.auto_anchor_batch_size
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

        result = {**body, "parent_hashes_xor": parent_xor, "hash": event_hash}
        if should_auto_seal:
            batch = self.seal_and_anchor_batch(tenant_id=tenant_id)
            result["auto_sealed_batch_id"] = batch["batch_id"]
        return result

    def list_events(
        self,
        tenant_id: str,
        *,
        limit: Optional[int] = None,
        since_seq: int = 0,
        request_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        conn = self._connect_reader()
        try:
            params: List[Any] = [tenant_id, int(since_seq)]
            sql = "SELECT * FROM audit_events WHERE tenant_id = ? AND seq > ?"
            if request_id:
                sql += " AND request_id = ?"
                params.append(request_id)
            sql += " ORDER BY seq ASC"
            if limit is not None:
                sql += " LIMIT ?"
                params.append(max(1, int(limit)))
            rows = conn.execute(sql, params).fetchall()
            return [self._row_to_event(r) for r in rows]
        finally:
            conn.close()

    def list_tenants(self) -> List[str]:
        conn = self._connect_reader()
        try:
            rows = conn.execute("SELECT DISTINCT tenant_id FROM audit_events ORDER BY tenant_id ASC").fetchall()
            return [str(r["tenant_id"]) for r in rows]
        finally:
            conn.close()

    def get_last_event_timestamp(self, tenant_id: Optional[str] = None) -> Optional[float]:
        conn = self._connect_reader()
        try:
            if tenant_id:
                row = conn.execute(
                    "SELECT MAX(timestamp) AS ts FROM audit_events WHERE tenant_id = ?",
                    (tenant_id,),
                ).fetchone()
            else:
                row = conn.execute("SELECT MAX(timestamp) AS ts FROM audit_events").fetchone()
            return float(row["ts"]) if row and row["ts"] is not None else None
        finally:
            conn.close()

    def check_clock(self, tenant_id: Optional[str] = None) -> ClockSyncStatus:
        return self.clock_checker.check(last_event_timestamp=self.get_last_event_timestamp(tenant_id))

    def verify_tenant(self, tenant_id: str, *, verify_anchors: bool = True) -> Dict[str, Any]:
        """Verify hash chain, DAG parent hashes, batch Merkle roots, Ed25519 signatures, and external anchors."""
        conn = self._connect_reader()
        try:
            rows = conn.execute(
                "SELECT * FROM audit_events WHERE tenant_id = ? ORDER BY seq ASC",
                (tenant_id,),
            ).fetchall()
            batches = conn.execute(
                "SELECT * FROM audit_batches WHERE tenant_id = ? ORDER BY start_seq ASC",
                (tenant_id,),
            ).fetchall()
            anchors = conn.execute(
                "SELECT * FROM merkle_anchors WHERE tenant_id = ? ORDER BY anchored_at ASC",
                (tenant_id,),
            ).fetchall()
        finally:
            conn.close()

        hash_by_id: Dict[str, str] = {}
        hash_by_seq: Dict[int, str] = {}
        prev_hash = GENESIS_PREV_HASH
        expected_seq = 1
        prev_ts: Optional[float] = None

        for row in rows:
            ev = self._row_to_event(row)
            if ev["seq"] != expected_seq:
                return {
                    "tenant_id": tenant_id,
                    "valid": False,
                    "reason": "sequence_gap_or_reorder",
                    "broken_event_id": ev["event_id"],
                    "expected_seq": expected_seq,
                    "actual_seq": ev["seq"],
                }
            if ev["prev_hash"] != prev_hash:
                return {
                    "tenant_id": tenant_id,
                    "valid": False,
                    "reason": "prev_hash_mismatch",
                    "broken_event_id": ev["event_id"],
                }
            parent_hashes: List[str] = []
            for pid in ev["parent_nodes"]:
                if pid not in hash_by_id:
                    return {
                        "tenant_id": tenant_id,
                        "valid": False,
                        "reason": "missing_parent_node",
                        "broken_event_id": ev["event_id"],
                        "missing_parent_id": pid,
                    }
                parent_hashes.append(hash_by_id[pid])
            expected_xor = xor_hex_hashes(parent_hashes)
            if ev["parent_hashes_xor"] != expected_xor:
                return {
                    "tenant_id": tenant_id,
                    "valid": False,
                    "reason": "parent_xor_mismatch",
                    "broken_event_id": ev["event_id"],
                }
            if prev_ts is not None and ev["timestamp"] < prev_ts:
                return {
                    "tenant_id": tenant_id,
                    "valid": False,
                    "reason": "timestamp_regression",
                    "broken_event_id": ev["event_id"],
                }
            body = self._canonical_body_from_event(ev)
            expected_hash = compute_chain_hash(prev_hash, body, expected_xor)
            if ev["hash"] != expected_hash:
                return {
                    "tenant_id": tenant_id,
                    "valid": False,
                    "reason": "hash_mismatch",
                    "broken_event_id": ev["event_id"],
                }
            hash_by_id[ev["event_id"]] = ev["hash"]
            hash_by_seq[ev["seq"]] = ev["hash"]
            prev_hash = ev["hash"]
            prev_ts = ev["timestamp"]
            expected_seq += 1

        # Verify signed batches
        batch_roots: Dict[str, str] = {}
        for b in batches:
            s_seq = int(b["start_seq"])
            e_seq = int(b["end_seq"])
            leaf_hashes = [hash_by_seq[i] for i in range(s_seq, e_seq + 1) if i in hash_by_seq]
            if len(leaf_hashes) != int(b["event_count"]):
                return {
                    "tenant_id": tenant_id,
                    "valid": False,
                    "reason": "batch_event_count_mismatch",
                    "broken_batch_id": b["batch_id"],
                }
            computed_root = compute_merkle_root(leaf_hashes)
            if computed_root != b["merkle_root"]:
                return {
                    "tenant_id": tenant_id,
                    "valid": False,
                    "reason": "batch_merkle_root_mismatch",
                    "broken_batch_id": b["batch_id"],
                }
            manifest = json.loads(b["manifest_json"])
            if not verify_batch_signature(manifest, b["signature_b64"], b["public_key_pem"]):
                return {
                    "tenant_id": tenant_id,
                    "valid": False,
                    "reason": "batch_signature_invalid",
                    "broken_batch_id": b["batch_id"],
                }
            batch_roots[b["batch_id"]] = b["merkle_root"]

        # Verify external anchors
        anchors_checked = 0
        if verify_anchors:
            for a in anchors:
                expected_root = batch_roots.get(a["batch_id"])
                if expected_root is None or a["merkle_root"] != expected_root:
                    return {
                        "tenant_id": tenant_id,
                        "valid": False,
                        "reason": "anchor_root_mismatch",
                        "broken_anchor_id": a["anchor_id"],
                    }
                receipt = json.loads(a["receipt_json"])
                if not self.anchor_sink.verify_receipt(receipt, expected_root):
                    return {
                        "tenant_id": tenant_id,
                        "valid": False,
                        "reason": "external_anchor_verification_failed",
                        "broken_anchor_id": a["anchor_id"],
                    }
                anchors_checked += 1

        return {
            "tenant_id": tenant_id,
            "valid": True,
            "events_checked": len(rows),
            "batches_checked": len(batches),
            "anchors_checked": anchors_checked,
            "head_hash": prev_hash,
        }

    def verify_all(self, *, verify_anchors: bool = True) -> Dict[str, Any]:
        tenants = self.list_tenants()
        results: Dict[str, Any] = {}
        all_valid = True
        for tid in tenants:
            res = self.verify_tenant(tid, verify_anchors=verify_anchors)
            results[tid] = res
            if not res["valid"]:
                all_valid = False
        clock = self.check_clock()
        return {
            "valid": all_valid and clock.healthy,
            "ledger_valid": all_valid,
            "clock_sync": clock.to_dict(),
            "tenants_checked": len(tenants),
            "tenants": results,
        }

    def set_retention_policy(
        self,
        *,
        tenant_id: str,
        retention_days: int,
        mode: str = "COMPLIANCE",
        auto_archive_worm: bool = True,
        updated_by: str,
    ) -> Dict[str, Any]:
        norm_mode = mode.upper()
        if norm_mode not in ("COMPLIANCE", "GOVERNANCE"):
            raise ValueError("mode must be COMPLIANCE or GOVERNANCE")
        if retention_days < 1:
            raise ValueError("retention_days must be >= 1")
        now = time.time()
        now_iso = _utc_iso(now)
        with self._write_lock:
            conn = self._connect_writer()
            try:
                conn.execute(
                    """
                    INSERT INTO retention_policies (tenant_id, retention_days, mode, auto_archive_worm, updated_by, updated_at, updated_at_iso)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(tenant_id) DO UPDATE SET
                        retention_days = excluded.retention_days,
                        mode = excluded.mode,
                        auto_archive_worm = excluded.auto_archive_worm,
                        updated_by = excluded.updated_by,
                        updated_at = excluded.updated_at,
                        updated_at_iso = excluded.updated_at_iso
                    """,
                    (tenant_id, int(retention_days), norm_mode, 1 if auto_archive_worm else 0, updated_by, now, now_iso),
                )
                conn.commit()
            finally:
                conn.close()

        policy = self.get_retention_policy(tenant_id)
        self.append_event(
            tenant_id=tenant_id,
            event_type="RETENTION_POLICY_UPDATED",
            agent_id="walmerklx-audit",
            actor=updated_by,
            action="set_retention_policy",
            summary=f"Set retention policy to {retention_days}d ({norm_mode})",
            policy_decision="ALLOW",
            payload=policy,
            outcome={"status": "UPDATED"},
        )
        return policy

    def get_retention_policy(self, tenant_id: str) -> Dict[str, Any]:
        conn = self._connect_reader()
        try:
            row = conn.execute(
                "SELECT * FROM retention_policies WHERE tenant_id = ?",
                (tenant_id,),
            ).fetchone()
        finally:
            conn.close()
        if not row:
            return {
                "tenant_id": tenant_id,
                "retention_days": 2555,
                "mode": "COMPLIANCE",
                "auto_archive_worm": True,
                "is_default": True,
            }
        return {
            "tenant_id": row["tenant_id"],
            "retention_days": int(row["retention_days"]),
            "mode": row["mode"],
            "auto_archive_worm": bool(row["auto_archive_worm"]),
            "updated_by": row["updated_by"],
            "updated_at": row["updated_at"],
            "updated_at_iso": row["updated_at_iso"],
            "is_default": False,
        }

    def create_legal_hold(
        self,
        *,
        tenant_id: str,
        reason: str,
        created_by: str,
        case_ref: Optional[str] = None,
        scope_type: str = "all",
        scope_value: Optional[str] = None,
    ) -> Dict[str, Any]:
        if scope_type not in ("all", "event_id", "request_id", "agent_id"):
            raise ValueError("scope_type must be one of: all, event_id, request_id, agent_id")
        if scope_type != "all" and not scope_value:
            raise ValueError(f"scope_value is required when scope_type='{scope_type}'")
        hold_id = f"hold_{uuid.uuid4().hex[:16]}"
        now = time.time()
        now_iso = _utc_iso(now)
        with self._write_lock:
            conn = self._connect_writer()
            try:
                conn.execute(
                    """
                    INSERT INTO legal_holds (hold_id, tenant_id, reason, case_ref, scope_type, scope_value, active, created_by, created_at, created_at_iso)
                    VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?)
                    """,
                    (hold_id, tenant_id, reason, case_ref, scope_type, scope_value, created_by, now, now_iso),
                )
                conn.execute(
                    """
                    INSERT INTO legal_hold_events (hold_event_id, hold_id, tenant_id, action, actor, reason, recorded_at, recorded_at_iso)
                    VALUES (?, ?, ?, 'CREATED', ?, ?, ?, ?)
                    """,
                    (f"hev_{uuid.uuid4().hex[:16]}", hold_id, tenant_id, created_by, reason, now, now_iso),
                )
                conn.commit()
            finally:
                conn.close()

        hold = {
            "hold_id": hold_id,
            "tenant_id": tenant_id,
            "reason": reason,
            "case_ref": case_ref,
            "scope_type": scope_type,
            "scope_value": scope_value,
            "active": True,
            "created_by": created_by,
            "created_at": now,
            "created_at_iso": now_iso,
        }
        self.append_event(
            tenant_id=tenant_id,
            event_type="LEGAL_HOLD_CREATED",
            agent_id="walmerklx-audit",
            actor=created_by,
            action="create_legal_hold",
            summary=f"Created legal hold {hold_id} ({scope_type})",
            policy_decision="ALLOW",
            payload=hold,
            outcome={"status": "ACTIVE"},
        )
        return hold

    def release_legal_hold(self, *, tenant_id: str, hold_id: str, actor: str, reason: str = "") -> Dict[str, Any]:
        now = time.time()
        now_iso = _utc_iso(now)
        with self._write_lock:
            conn = self._connect_writer()
            try:
                row = conn.execute(
                    "SELECT * FROM legal_holds WHERE hold_id = ? AND tenant_id = ?",
                    (hold_id, tenant_id),
                ).fetchone()
                if not row:
                    raise KeyError(f"Legal hold '{hold_id}' not found for tenant '{tenant_id}'.")
                conn.execute("UPDATE legal_holds SET active = 0 WHERE hold_id = ? AND tenant_id = ?", (hold_id, tenant_id))
                conn.execute(
                    """
                    INSERT INTO legal_hold_events (hold_event_id, hold_id, tenant_id, action, actor, reason, recorded_at, recorded_at_iso)
                    VALUES (?, ?, ?, 'RELEASED', ?, ?, ?, ?)
                    """,
                    (f"hev_{uuid.uuid4().hex[:16]}", hold_id, tenant_id, actor, reason, now, now_iso),
                )
                conn.commit()
            finally:
                conn.close()

        result = {"hold_id": hold_id, "tenant_id": tenant_id, "active": False, "released_by": actor, "released_at_iso": now_iso}
        self.append_event(
            tenant_id=tenant_id,
            event_type="LEGAL_HOLD_RELEASED",
            agent_id="walmerklx-audit",
            actor=actor,
            action="release_legal_hold",
            summary=f"Released legal hold {hold_id}",
            policy_decision="ALLOW",
            payload={**result, "reason": reason},
            outcome={"status": "RELEASED"},
        )
        return result

    def list_legal_holds(self, tenant_id: str, *, active_only: bool = False) -> List[Dict[str, Any]]:
        conn = self._connect_reader()
        try:
            sql = "SELECT * FROM legal_holds WHERE tenant_id = ?"
            params: List[Any] = [tenant_id]
            if active_only:
                sql += " AND active = 1"
            sql += " ORDER BY created_at DESC"
            rows = conn.execute(sql, params).fetchall()
            return [
                {
                    "hold_id": r["hold_id"],
                    "tenant_id": r["tenant_id"],
                    "reason": r["reason"],
                    "case_ref": r["case_ref"],
                    "scope_type": r["scope_type"],
                    "scope_value": r["scope_value"],
                    "active": bool(r["active"]),
                    "created_by": r["created_by"],
                    "created_at": r["created_at"],
                    "created_at_iso": r["created_at_iso"],
                }
                for r in rows
            ]
        finally:
            conn.close()

    def evaluate_retention(self, tenant_id: str) -> Dict[str, Any]:
        policy = self.get_retention_policy(tenant_id)
        holds = self.list_legal_holds(tenant_id, active_only=True)
        cutoff = time.time() - policy["retention_days"] * 86400.0
        events = self.list_events(tenant_id)

        retained = 0
        eligible_for_archive_expiry = 0
        blocked_by_legal_hold = 0
        for ev in events:
            held = any(
                h["scope_type"] == "all"
                or (h["scope_type"] == "event_id" and h["scope_value"] == ev["event_id"])
                or (h["scope_type"] == "request_id" and h["scope_value"] == ev["request_id"])
                or (h["scope_type"] == "agent_id" and h["scope_value"] == ev["agent_id"])
                for h in holds
            )
            if held:
                blocked_by_legal_hold += 1
            elif ev["timestamp"] < cutoff:
                eligible_for_archive_expiry += 1
            else:
                retained += 1

        return {
            "tenant_id": tenant_id,
            "policy": policy,
            "active_legal_holds": len(holds),
            "total_events": len(events),
            "retained_events": retained,
            "blocked_by_legal_hold": blocked_by_legal_hold,
            "eligible_after_retention": eligible_for_archive_expiry,
            "in_ledger_deletion_allowed": False,
        }

    def seal_and_anchor_batch(self, *, tenant_id: str) -> Dict[str, Any]:
        """Seal all unsealed events for a tenant into a signed Merkle batch, store in WORM, and anchor externally."""
        with self._write_lock:
            conn = self._connect_writer()
            try:
                last_b = conn.execute(
                    "SELECT COALESCE(MAX(end_seq), 0) AS max_seq FROM audit_batches WHERE tenant_id = ?",
                    (tenant_id,),
                ).fetchone()
                start_after = int(last_b["max_seq"])
                rows = conn.execute(
                    "SELECT * FROM audit_events WHERE tenant_id = ? AND seq > ? ORDER BY seq ASC",
                    (tenant_id, start_after),
                ).fetchall()
                if not rows:
                    raise ValueError(f"No unsealed events available to seal for tenant '{tenant_id}'.")

                events = [self._row_to_event(r) for r in rows]
                start_seq = int(events[0]["seq"])
                end_seq = int(events[-1]["seq"])
                leaf_hashes = [ev["hash"] for ev in events]
                merkle_root = compute_merkle_root(leaf_hashes)
                now = time.time()
                now_iso = _utc_iso(now)
                batch_id = f"batch_{tenant_id}_{start_seq}_{end_seq}_{uuid.uuid4().hex[:8]}"

                manifest = {
                    "batch_id": batch_id,
                    "tenant_id": tenant_id,
                    "start_seq": start_seq,
                    "end_seq": end_seq,
                    "event_count": len(events),
                    "first_hash": leaf_hashes[0],
                    "last_hash": leaf_hashes[-1],
                    "merkle_root": merkle_root,
                    "sealed_at": now,
                    "sealed_at_iso": now_iso,
                }
                sig_env = self.signer.sign(manifest)

                retention = self.get_retention_policy(tenant_id)
                has_global_hold = any(h["scope_type"] == "all" for h in self.list_legal_holds(tenant_id, active_only=True))

                worm_key = f"tenants/{tenant_id}/batches/{batch_id}.json"
                worm_bundle = {
                    "manifest": manifest,
                    "signature": {
                        "algorithm": sig_env.algorithm,
                        "key_id": sig_env.key_id,
                        "signature_b64": sig_env.signature_b64,
                        "public_key_pem": sig_env.public_key_pem,
                    },
                    "events": events,
                }
                worm_meta = self.worm_store.put_object(
                    worm_key,
                    canonical_json_bytes(worm_bundle),
                    retention_days=retention["retention_days"],
                    retention_mode=retention["mode"],
                    legal_hold=has_global_hold,
                )

                anchor_id = f"anc_{batch_id}"
                anchor_payload = {
                    "anchor_id": anchor_id,
                    "tenant_id": tenant_id,
                    "batch_id": batch_id,
                    "start_seq": start_seq,
                    "end_seq": end_seq,
                    "merkle_root": merkle_root,
                    "key_id": sig_env.key_id,
                    "signature_b64": sig_env.signature_b64,
                    "worm_object_key": worm_meta.object_key,
                    "worm_sha256": worm_meta.sha256,
                    "anchored_at_iso": now_iso,
                }
                receipt = self.anchor_sink.publish(anchor_payload)

                conn.execute(
                    """
                    INSERT INTO audit_batches (
                        batch_id, tenant_id, start_seq, end_seq, event_count,
                        merkle_root, first_hash, last_hash, manifest_json,
                        signature_alg, key_id, signature_b64, public_key_pem,
                        worm_object_key, worm_sha256, created_at, created_at_iso
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        batch_id,
                        tenant_id,
                        start_seq,
                        end_seq,
                        len(events),
                        merkle_root,
                        leaf_hashes[0],
                        leaf_hashes[-1],
                        json.dumps(manifest, sort_keys=True),
                        sig_env.algorithm,
                        sig_env.key_id,
                        sig_env.signature_b64,
                        sig_env.public_key_pem,
                        worm_meta.object_key,
                        worm_meta.sha256,
                        now,
                        now_iso,
                    ),
                )
                conn.execute(
                    """
                    INSERT INTO merkle_anchors (
                        anchor_id, tenant_id, batch_id, merkle_root, sink_type,
                        destination, external_ref, checksum_sha256, receipt_json,
                        anchored_at, anchored_at_iso
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        receipt.anchor_id,
                        tenant_id,
                        batch_id,
                        merkle_root,
                        receipt.sink_type,
                        receipt.destination,
                        receipt.external_ref,
                        receipt.checksum_sha256,
                        json.dumps(receipt.to_dict(), sort_keys=True),
                        receipt.anchored_at,
                        receipt.anchored_at_iso,
                    ),
                )
                conn.commit()

                return {
                    "batch_id": batch_id,
                    "tenant_id": tenant_id,
                    "start_seq": start_seq,
                    "end_seq": end_seq,
                    "event_count": len(events),
                    "merkle_root": merkle_root,
                    "signature_alg": sig_env.algorithm,
                    "key_id": sig_env.key_id,
                    "signature_b64": sig_env.signature_b64,
                    "public_key_pem": sig_env.public_key_pem,
                    "worm": worm_meta.to_dict(),
                    "anchor": receipt.to_dict(),
                }
            finally:
                conn.close()

    def list_batches(self, tenant_id: str) -> List[Dict[str, Any]]:
        conn = self._connect_reader()
        try:
            rows = conn.execute(
                "SELECT * FROM audit_batches WHERE tenant_id = ? ORDER BY start_seq ASC",
                (tenant_id,),
            ).fetchall()
            return [
                {
                    "batch_id": r["batch_id"],
                    "tenant_id": r["tenant_id"],
                    "start_seq": r["start_seq"],
                    "end_seq": r["end_seq"],
                    "event_count": r["event_count"],
                    "merkle_root": r["merkle_root"],
                    "first_hash": r["first_hash"],
                    "last_hash": r["last_hash"],
                    "signature_alg": r["signature_alg"],
                    "key_id": r["key_id"],
                    "signature_b64": r["signature_b64"],
                    "worm_object_key": r["worm_object_key"],
                    "worm_sha256": r["worm_sha256"],
                    "created_at_iso": r["created_at_iso"],
                }
                for r in rows
            ]
        finally:
            conn.close()

    def list_anchors(self, tenant_id: str) -> List[Dict[str, Any]]:
        conn = self._connect_reader()
        try:
            rows = conn.execute(
                "SELECT * FROM merkle_anchors WHERE tenant_id = ? ORDER BY anchored_at ASC",
                (tenant_id,),
            ).fetchall()
            return [json.loads(r["receipt_json"]) for r in rows]
        finally:
            conn.close()

    def get_merkle_proof_for_event(self, tenant_id: str, event_id: str) -> Dict[str, Any]:
        conn = self._connect_reader()
        try:
            ev_row = conn.execute(
                "SELECT seq, hash FROM audit_events WHERE tenant_id = ? AND event_id = ?",
                (tenant_id, event_id),
            ).fetchone()
            if not ev_row:
                raise KeyError(f"Event '{event_id}' not found in tenant '{tenant_id}'.")
            seq = int(ev_row["seq"])
            b_row = conn.execute(
                "SELECT * FROM audit_batches WHERE tenant_id = ? AND start_seq <= ? AND end_seq >= ? LIMIT 1",
                (tenant_id, seq, seq),
            ).fetchone()
            if not b_row:
                raise ValueError(f"Event '{event_id}' (seq={seq}) has not yet been sealed into a Merkle batch.")
            leaves = [
                str(r["hash"])
                for r in conn.execute(
                    "SELECT hash FROM audit_events WHERE tenant_id = ? AND seq >= ? AND seq <= ? ORDER BY seq ASC",
                    (tenant_id, int(b_row["start_seq"]), int(b_row["end_seq"])),
                ).fetchall()
            ]
            leaf_index = seq - int(b_row["start_seq"])
            proof = build_merkle_proof(leaves, leaf_index)
            verified = verify_merkle_proof(str(ev_row["hash"]), proof, str(b_row["merkle_root"]))
            return {
                "tenant_id": tenant_id,
                "event_id": event_id,
                "seq": seq,
                "event_hash": str(ev_row["hash"]),
                "batch_id": b_row["batch_id"],
                "merkle_root": b_row["merkle_root"],
                "proof": proof,
                "verified": verified,
            }
        finally:
            conn.close()

    def trace_request_forensics(self, tenant_id: str, request_id: str) -> Dict[str, Any]:
        """Reconstruct a forensic report answering all 9 core audit questions for a request."""
        events = self.list_events(tenant_id, request_id=request_id)
        if not events:
            return {"tenant_id": tenant_id, "request_id": request_id, "found": False, "events": []}

        first = events[0]
        last = events[-1]
        agents = sorted({e["agent_id"] for e in events if e.get("agent_id")})
        policies = [
            {
                "event_id": e["event_id"],
                "policy_id": e.get("policy_id"),
                "policy_version": e.get("policy_version"),
                "decision": e.get("policy_decision"),
                "reason": e.get("policy_reason"),
            }
            for e in events
            if e.get("policy_id") or e.get("policy_decision")
        ]
        tools = [tool for e in events for tool in (e.get("tools_called") or [])]
        models = [e["model"] for e in events if e.get("model")]
        exposures = [e["data_exposed"] for e in events if e.get("data_exposed")]
        approvals = [
            e["human_approval"]
            for e in events
            if e.get("human_approval") and (e["human_approval"].get("required") or e["human_approval"].get("approver_id"))
        ]

        return {
            "tenant_id": tenant_id,
            "request_id": request_id,
            "found": True,
            "event_count": len(events),
            "answers": {
                "what_happened": [
                    {"event_id": e["event_id"], "event_type": e["event_type"], "action": e.get("action"), "summary": e.get("summary")}
                    for e in events
                ],
                "who_initiated_it": first.get("initiator") or {"user_id": first.get("actor")},
                "which_agent_acted": agents,
                "which_policy_allowed_it": policies,
                "which_tools_were_called": tools,
                "which_model_responded": models,
                "what_data_was_exposed": exposures,
                "what_human_approved_it": approvals,
                "what_was_the_final_outcome": last.get("outcome"),
            },
            "events": events,
        }
