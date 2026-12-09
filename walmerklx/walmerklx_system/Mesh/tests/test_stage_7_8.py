import os
import sys
import tempfile
import sqlite3
import pytest

# Ensure the src package is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from siem.trust import BayesianTrustEngine
from security.risk import RiskModel
from security.decision_engine import DecisionEngine


@pytest.fixture()
def db_path():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    if os.path.exists(path):
        os.remove(path)


# --------------------------------------------------------------------------
# Stage 7 — Bayesian Trust Engine Tests
# --------------------------------------------------------------------------

def test_bayesian_trust_math_and_persistence(db_path):
    # Initialize engine with temp db
    engine1 = BayesianTrustEngine(db_path=db_path)
    
    # Assert uniform prior (alpha=1.0, beta=1.0)
    assert engine1.get_expected_trust("agent_a") == pytest.approx(0.5)
    assert engine1.get_variance("agent_a") == pytest.approx(1.0 * 1.0 / (4.0 * 3.0))
    assert engine1.get_confidence("agent_a") == 0.0
    
    # Record positive evidence
    engine1.record_evidence("agent_a", is_positive=True, weight=1, event_id="ev_1")
    # alpha should now be 2.0, beta=1.0
    assert engine1.get_expected_trust("agent_a") == pytest.approx(2.0 / 3.0)
    assert engine1.get_confidence("agent_a") > 0.0

    # Record negative evidence
    engine1.record_evidence("agent_a", is_positive=False, weight=2, event_id="ev_2")
    # alpha=2.0, beta=3.0
    assert engine1.get_expected_trust("agent_a") == pytest.approx(2.0 / 5.0)

    # Test persistence by instantiating a new engine pointing to the same DB
    engine2 = BayesianTrustEngine(db_path=db_path)
    assert engine2.get_expected_trust("agent_a") == pytest.approx(2.0 / 5.0)
    
    metrics = engine2.get_trust_metrics("agent_a")
    assert metrics["mean"] == pytest.approx(0.4)
    assert metrics["confidence"] > 0.0


# --------------------------------------------------------------------------
# Stage 8 — Risk Model & Decision Engine Tests
# --------------------------------------------------------------------------

def test_risk_model_hard_constraints():
    model = RiskModel()
    
    # 1. Invalid identity -> CRITICAL
    res = model.evaluate_risk(
        identity_valid=False,
        capability_valid=True,
        opa_allow=True,
        drift_score=0.1,
        entropy_score=2.0,
        trust_score=0.9
    )
    assert res["risk_level"] == "CRITICAL"
    assert res["hard_deny"] is True
    
    # 2. Invalid capability -> CRITICAL
    res = model.evaluate_risk(
        identity_valid=True,
        capability_valid=False,
        opa_allow=True,
        drift_score=0.1,
        entropy_score=2.0,
        trust_score=0.9
    )
    assert res["risk_level"] == "CRITICAL"
    assert res["hard_deny"] is True

    # 3. OPA deny -> HIGH
    res = model.evaluate_risk(
        identity_valid=True,
        capability_valid=True,
        opa_allow=False,
        drift_score=0.1,
        entropy_score=2.0,
        trust_score=0.9
    )
    assert res["risk_level"] == "HIGH"
    assert res["hard_deny"] is True

    # 4. Provenance tainted -> CRITICAL
    res = model.evaluate_risk(
        identity_valid=True,
        capability_valid=True,
        opa_allow=True,
        drift_score=0.1,
        entropy_score=2.0,
        trust_score=0.9,
        provenance_result={"is_tainted": True, "prov_id": "prov_tainted"}
    )
    assert res["risk_level"] == "CRITICAL"
    assert res["hard_deny"] is True


def test_risk_model_soft_signals():
    model = RiskModel()
    
    # No soft signals active -> LOW
    res = model.evaluate_risk(
        identity_valid=True,
        capability_valid=True,
        opa_allow=True,
        drift_score=0.1,
        entropy_score=2.0,
        trust_score=0.9
    )
    assert res["risk_level"] == "LOW"
    assert res["score"] == 0.0
    
    # Semantic drift active (0.6) -> +40 pts -> MEDIUM
    res = model.evaluate_risk(
        identity_valid=True,
        capability_valid=True,
        opa_allow=True,
        drift_score=0.6,
        entropy_score=2.0,
        trust_score=0.9
    )
    assert res["risk_level"] == "MEDIUM"
    assert res["score"] == 40.0

    # High entropy active (5.0) + Low trust (0.2) -> +30 + +30 -> 60 pts -> MEDIUM
    res = model.evaluate_risk(
        identity_valid=True,
        capability_valid=True,
        opa_allow=True,
        drift_score=0.1,
        entropy_score=5.0,
        trust_score=0.2
    )
    assert res["risk_level"] == "MEDIUM"
    assert res["score"] == 60.0

    # Extreme semantic drift (0.9) + Very High entropy (5.8) + Very Low trust (0.1) -> HIGH (capped score 100)
    res = model.evaluate_risk(
        identity_valid=True,
        capability_valid=True,
        opa_allow=True,
        drift_score=0.9,
        entropy_score=5.8,
        trust_score=0.1
    )
    assert res["risk_level"] == "HIGH"
    assert res["score"] == 100.0


def test_decision_engine_persistence_and_enforcement(db_path):
    engine = DecisionEngine(db_path=db_path)
    model = RiskModel()
    
    # Case 1: All checks pass -> ALLOW
    risk_res = model.evaluate_risk(True, True, True, 0.1, 2.0, 0.9)
    decision = engine.evaluate(
        request_id="req_allow",
        agent_id="agent_a",
        resource="tool_a",
        action="execute",
        risk_evaluation=risk_res,
        identity_result={"valid": True},
        capability_result={"valid": True},
        opa_result={"allow": True}
    )
    assert decision["decision"] == "ALLOW"
    assert decision["soar_action"] == "NONE"
    
    # Case 2: Hard deny (invalid cap) -> DENY, TERMINATE soar action (critical)
    risk_res_deny = model.evaluate_risk(True, False, True, 0.1, 2.0, 0.9)
    decision_deny = engine.evaluate(
        request_id="req_deny",
        agent_id="agent_a",
        resource="tool_a",
        action="execute",
        risk_evaluation=risk_res_deny,
        identity_result={"valid": True},
        capability_result={"valid": False},
        opa_result={"allow": True}
    )
    assert decision_deny["decision"] == "DENY"
    assert decision_deny["soar_action"] == "TERMINATE" # Critical risk level

    # Check persistence in sqlite
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT decision, soar_action, risk_level FROM decisions WHERE request_id=?", ("req_deny",))
    row = cursor.fetchone()
    conn.close()
    
    assert row is not None
    assert row[0] == "DENY"
    assert row[1] == "TERMINATE"
    assert row[2] == "CRITICAL"
