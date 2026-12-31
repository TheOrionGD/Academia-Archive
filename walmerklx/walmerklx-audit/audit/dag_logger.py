import json
import hashlib
import sqlite3
from typing import Optional, List

try:
    from db.db_utils import managed_connection, execute_with_retry
except ImportError:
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

    def execute_with_retry(operation, max_retries: int = 5, initial_backoff: float = 0.05, max_backoff: float = 1.0, operation_name: str = "database_operation"):
        return operation()


class DAGLogger:
    """
    Causal DAG-based Cryptographic Audit Logger with High-Concurrency Persistence.
    Implements H(v) = SHA3-256(canonical_data(v) || XOR(parent_hashes))
    """
    def __init__(self, db_path: str = "audit_dag.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        def _init():
            with managed_connection(self.db_path, commit=True) as conn:
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS audit_events (
                        node_id TEXT PRIMARY KEY,
                        request_id TEXT,
                        timestamp REAL,
                        event_type TEXT,
                        agent_id TEXT,
                        source TEXT,
                        destination TEXT,
                        parent_nodes TEXT,  -- JSON list of parent node_ids
                        event_data TEXT,    -- JSON
                        hash TEXT
                    )
                ''')
        execute_with_retry(_init, operation_name="dag_logger_init_db")

    def _xor_hex_strings(self, hex_strings: List[str]) -> str:
        if not hex_strings:
            return "00" * 32  # 32 bytes of zeros
        result = int(hex_strings[0], 16)
        for h in hex_strings[1:]:
            result ^= int(h, 16)
        return format(result, '064x')

    def log_event(self, request_id: str, timestamp: float, event_type: str, 
                  agent_id: str, source: str, destination: str, 
                  parent_nodes: List[str], event_data: dict) -> str:

        def _do_log() -> str:
            with managed_connection(self.db_path, commit=True) as conn:
                cursor = conn.cursor()

                # Get parent hashes
                parent_hashes = []
                for p in parent_nodes:
                    cursor.execute("SELECT hash FROM audit_events WHERE node_id=?", (p,))
                    row = cursor.fetchone()
                    if row:
                        parent_hashes.append(row[0])

                # Calculate XOR of parent hashes
                parents_xor = self._xor_hex_strings(parent_hashes)

                # Canonical Data
                canonical_data = json.dumps({
                    "request_id": request_id,
                    "timestamp": timestamp,
                    "event_type": event_type,
                    "agent_id": agent_id,
                    "source": source,
                    "destination": destination,
                    "event_data": event_data
                }, sort_keys=True, separators=(',', ':'))

                # H(v) = SHA3-256(canonical_data(v) || XOR(parent_hashes))
                hasher = hashlib.sha3_256()
                hasher.update(canonical_data.encode('utf-8'))
                hasher.update(parents_xor.encode('utf-8'))
                node_hash = hasher.hexdigest()

                node_id = f"evt_{hashlib.sha256(node_hash.encode('utf-8')).hexdigest()[:32]}"

                cursor.execute('''
                    INSERT OR REPLACE INTO audit_events 
                    (node_id, request_id, timestamp, event_type, agent_id, source, destination, parent_nodes, event_data, hash)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (node_id, request_id, timestamp, event_type, agent_id, source, destination, 
                      json.dumps(parent_nodes), json.dumps(event_data), node_hash))

                return node_id

        return execute_with_retry(_do_log, operation_name="dag_logger_log_event")
