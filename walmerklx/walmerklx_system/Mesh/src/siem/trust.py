import time
import os
import sqlite3
import json
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

_DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "..", "walmerklx_decisions.db")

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


class BayesianTrustEngine:
    """
    Bayesian Reputation Engine using Beta distribution (alpha, beta).
    Tracks trust scores based on positive and negative evidence.
    Persisted to SQLite.
    """
    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or _DB_PATH
        self._init_db()
        
    def _init_db(self):
        def _init():
            with managed_connection(self.db_path, commit=True) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS bayesian_trust (
                        agent_id TEXT PRIMARY KEY,
                        alpha REAL NOT NULL,
                        beta REAL NOT NULL
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS trust_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        agent_id TEXT NOT NULL,
                        timestamp REAL NOT NULL,
                        is_positive INTEGER NOT NULL,
                        weight INTEGER NOT NULL,
                        event_id TEXT
                    )
                """)
        try:
            execute_with_retry(_init, operation_name="trust_init_db")
        except Exception as e:
            logger.error(f"[BayesianTrustEngine] Failed to initialize DB: {e}")

    def _get_agent(self, agent_id: str) -> dict:
        def _fetch():
            with managed_connection(self.db_path, commit=False) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT alpha, beta FROM bayesian_trust WHERE agent_id=?", (agent_id,))
                row = cursor.fetchone()
                if row:
                    return {"alpha": row[0], "beta": row[1]}
                return None
        try:
            res = execute_with_retry(_fetch, operation_name="trust_get_agent")
            if res:
                return res
        except Exception as e:
            logger.error(f"[BayesianTrustEngine] Failed to load agent trust: {e}")
        
        # Neutral prior: alpha=1, beta=1 (uniform distribution)
        return {"alpha": 1.0, "beta": 1.0}

    def _save_agent(self, agent_id: str, alpha: float, beta: float):
        def _save():
            with managed_connection(self.db_path, commit=True) as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO bayesian_trust (agent_id, alpha, beta) VALUES (?, ?, ?)",
                    (agent_id, alpha, beta)
                )
        try:
            execute_with_retry(_save, operation_name="trust_save_agent")
        except Exception as e:
            logger.error(f"[BayesianTrustEngine] Failed to save agent trust: {e}")

    def record_evidence(self, agent_id: str, is_positive: bool, weight: int = 1, event_id: Optional[str] = None):
        agent = self._get_agent(agent_id)
        
        alpha = agent["alpha"]
        beta = agent["beta"]
        
        if is_positive:
            alpha += weight
        else:
            beta += weight
            
        self._save_agent(agent_id, alpha, beta)
        
        def _insert_history():
            with managed_connection(self.db_path, commit=True) as conn:
                conn.execute(
                    "INSERT INTO trust_history (agent_id, timestamp, is_positive, weight, event_id) VALUES (?, ?, ?, ?, ?)",
                    (agent_id, time.time(), 1 if is_positive else 0, weight, event_id)
                )
        try:
            execute_with_retry(_insert_history, operation_name="trust_record_history")
        except Exception as e:
            logger.error(f"[BayesianTrustEngine] Failed to save trust history: {e}")


    def get_expected_trust(self, agent_id: str) -> float:
        """
        E[T] = alpha / (alpha + beta)
        Returns a value between 0.0 and 1.0 (mean)
        """
        agent = self._get_agent(agent_id)
        alpha = agent["alpha"]
        beta = agent["beta"]
        return float(alpha / (alpha + beta))

    def get_variance(self, agent_id: str) -> float:
        """
        Var[T] = (alpha * beta) / ((alpha + beta)^2 * (alpha + beta + 1))
        """
        agent = self._get_agent(agent_id)
        alpha = agent["alpha"]
        beta = agent["beta"]
        return float((alpha * beta) / (((alpha + beta) ** 2) * (alpha + beta + 1)))

    def get_confidence(self, agent_id: str) -> float:
        """
        Confidence grows as we collect more evidence (alpha + beta increases).
        We define it asymptotically approaching 1.0.
        """
        agent = self._get_agent(agent_id)
        alpha = agent["alpha"]
        beta = agent["beta"]
        total_evidence = alpha + beta - 2.0 # excluding the prior
        if total_evidence <= 0:
            return 0.0
        return float(1.0 - (1.0 / (total_evidence + 1)))

    def get_trust_metrics(self, agent_id: str) -> dict:
        return {
            "mean": float(self.get_expected_trust(agent_id)),
            "variance": float(self.get_variance(agent_id)),
            "confidence": float(self.get_confidence(agent_id))
        }

    def is_trusted(self, agent_id: str, threshold: float = 0.5) -> bool:
        """
        Determines if the expected trust exceeds the threshold.
        """
        return self.get_expected_trust(agent_id) >= threshold

