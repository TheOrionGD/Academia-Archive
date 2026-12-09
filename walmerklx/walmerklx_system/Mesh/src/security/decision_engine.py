import time
import uuid
import json
import sqlite3
import os
import logging
from typing import Optional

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


def _init_decisions_db(db_path: str):
    def _init():
        with managed_connection(db_path, commit=True) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS decisions (
                    decision_id     TEXT PRIMARY KEY,
                    request_id      TEXT NOT NULL,
                    agent_id        TEXT NOT NULL,
                    resource        TEXT,
                    action          TEXT,
                    decision        TEXT NOT NULL,
                    soar_action     TEXT,
                    reason          TEXT,
                    risk_level      TEXT,
                    risk_score      REAL,
                    opa_allow       INTEGER,
                    identity_valid  INTEGER,
                    cap_valid       INTEGER,
                    trust_mean      REAL,
                    entropy         REAL,
                    drift           REAL,
                    full_json       TEXT,
                    timestamp       REAL NOT NULL
                )
            """)
    execute_with_retry(_init, operation_name="decision_engine_init_db")



class DecisionEngine:
    """
    Real explainable security decision engine.

    Consumes all component results (identity, capability, OPA, provenance,
    SIEM, trust, risk) and produces a fully-documented decision record
    that is persisted to SQLite.

    Hard security constraints (invalid identity, invalid capability, OPA deny,
    CRITICAL risk) always override soft signals and force DENY.
    """

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or _DB_PATH
        _init_decisions_db(self.db_path)

    def evaluate(
        self,
        request_id: str,
        agent_id: str,
        resource: str,
        action: str,
        risk_evaluation: dict,
        identity_result: Optional[dict] = None,
        capability_result: Optional[dict] = None,
        opa_result: Optional[dict] = None,
        provenance_result: Optional[dict] = None,
        siem_result: Optional[dict] = None,
        trust_result: Optional[dict] = None,
    ) -> dict:
        decision_id = f"dec_{uuid.uuid4().hex}"
        timestamp = time.time()

        identity_result  = identity_result  or {}
        capability_result = capability_result or {}
        opa_result       = opa_result        or {}
        provenance_result = provenance_result or {}
        siem_result      = siem_result       or {}
        trust_result     = trust_result      or {}

        risk_level = risk_evaluation.get("risk_level", "HIGH")
        risk_score = risk_evaluation.get("score", 100.0)
        risk_reason = risk_evaluation.get("reason", "Unknown risk reason")

        # ── HARD SECURITY CONSTRAINTS ─────────────────────────────────────
        # These always override soft signals.
        hard_deny_reasons = []

        if not identity_result.get("valid", True):
            hard_deny_reasons.append("Identity verification failed")

        if not capability_result.get("valid", True):
            hard_deny_reasons.append("Capability verification failed")

        if not opa_result.get("allow", True):
            deny_reasons = opa_result.get("deny_reasons", [])
            reasons_str = f"reasons: {', '.join(deny_reasons)}" if deny_reasons else "reason: policy disallowed"
            hard_deny_reasons.append(
                f"OPA/DIFC policy denied — {reasons_str} — tool labels: {opa_result.get('tool_labels', {})}"
            )

        if risk_level == "CRITICAL":
            hard_deny_reasons.append(f"Risk level CRITICAL: {risk_reason}")

        # ── DECISION ──────────────────────────────────────────────────────
        if hard_deny_reasons:
            decision = "DENY"
            soar_action = "TERMINATE" if risk_level == "CRITICAL" else "RESTRICT"
            reason = " | ".join(hard_deny_reasons)
        elif risk_level == "HIGH":
            decision = "DENY"
            soar_action = "RESTRICT"
            reason = f"High risk: {risk_reason}"
        elif risk_level == "MEDIUM":
            decision = "ALLOW"
            soar_action = "MONITOR"
            reason = f"Medium risk (allowed with monitoring): {risk_reason}"
        else:
            decision = "ALLOW"
            soar_action = "NONE"
            reason = "All security checks passed. Risk: LOW."

        record = {
            "decision_id":        decision_id,
            "request_id":         request_id,
            "agent_id":           agent_id,
            "resource":           resource,
            "action":             action,
            "decision":           decision,
            "soar_action":        soar_action,
            "reason":             reason,
            "risk_level":         risk_level,
            "risk_score":         risk_score,
            "identity_result":    identity_result,
            "capability_result":  capability_result,
            "opa_result":         opa_result,
            "provenance_result":  provenance_result,
            "siem_result":        siem_result,
            "trust_result":       trust_result,
            "risk_result":        risk_evaluation,
            "timestamp":          timestamp,
        }

        self._persist(record)
        logger.info(
            f"[DecisionEngine] {decision} — {agent_id} → {resource}:{action} "
            f"risk={risk_level} reason={reason[:80]}"
        )
        return record

    # ------------------------------------------------------------------

    def _persist(self, record: dict):
        def _do_persist():
            with managed_connection(self.db_path, commit=True) as conn:
                conn.execute("""
                    INSERT OR IGNORE INTO decisions
                    (decision_id, request_id, agent_id, resource, action, decision,
                     soar_action, reason, risk_level, risk_score, opa_allow,
                     identity_valid, cap_valid, trust_mean, entropy, drift,
                     full_json, timestamp)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """, (
                    record["decision_id"],
                    record["request_id"],
                    record["agent_id"],
                    record["resource"],
                    record["action"],
                    record["decision"],
                    record["soar_action"],
                    record["reason"],
                    record["risk_level"],
                    record.get("risk_score"),
                    int(record.get("opa_result", {}).get("allow", False)),
                    int(record.get("identity_result", {}).get("valid", False)),
                    int(record.get("capability_result", {}).get("valid", False)),
                    record.get("trust_result", {}).get("mean"),
                    record.get("siem_result", {}).get("entropy"),
                    record.get("siem_result", {}).get("drift"),
                    json.dumps(record, default=str),
                    record["timestamp"],
                ))
        try:
            execute_with_retry(_do_persist, operation_name="decision_engine_persist")
        except Exception as e:
            logger.error(f"[DecisionEngine] Failed to persist decision: {e}")

