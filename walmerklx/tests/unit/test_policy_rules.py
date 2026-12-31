"""Unit tests for Walmerklx policy rules and decision engine."""

from __future__ import annotations

import pytest

from opaf.authorization_engine import (
    AuthorizationRequest,
    FormalPolicyEngine,
    HumanApproval,
    PolicyBundle,
    PolicyCapability,
    PolicyRule,
)
from security.decision_engine import DecisionEngine

pytestmark = pytest.mark.unit

NOW = 1_700_000_000.0
ACTOR = "spiffe://dev.walmerklx.internal/agent/finance_agent"
DEST = "spiffe://dev.walmerklx.internal/service/walmerklx-tool-gateway"


def _make_cap(**overrides) -> PolicyCapability:
    base = dict(
        capability_id="cap_unit_1",
        tenant_id="tenant-alpha",
        holder_spiffe_id=ACTOR,
        audience=DEST,
        allowed_actions=frozenset({"read_report", "wire_transfer"}),
        allowed_resources=frozenset({"report:q1", "account:treasury"}),
        max_data_classification="CONFIDENTIAL",
        issued_at=NOW - 30,
        expires_at=NOW + 300,
        delegation_depth=0,
        max_delegation_depth=2,
        budget_limit=100.0,
        budget_used=20.0,
        revoked=False,
    )
    base.update(overrides)
    return PolicyCapability(**base)


def test_formal_policy_default_deny_on_empty_bundle():
    engine = FormalPolicyEngine()
    decision = engine.evaluate(
        AuthorizationRequest(
            actor_id=ACTOR,
            tenant_id="tenant-alpha",
            resource="report:q1",
            action="read_report",
            destination_workload_id=DEST,
            capability=_make_cap(),
            now=NOW,
        )
    )
    assert decision.decision == "DENY"
    assert decision.policy_version == "v1.0.0"


def test_formal_policy_rule_matching_and_tenant_scoping():
    engine = FormalPolicyEngine()
    engine.activate_bundle(
        PolicyBundle(
            version="v1.1.0",
            description="Tenant-scoped read rule",
            rules=(
                PolicyRule("r-read", "tenant-alpha", "read_report", "report:q1", "CONFIDENTIAL", False, 50.0),
                PolicyRule("r-wire", "tenant-alpha", "wire_transfer", "account:treasury", "CONFIDENTIAL", True, 50.0),
            ),
        )
    )

    ok = engine.evaluate(
        AuthorizationRequest(ACTOR, "tenant-alpha", "report:q1", "read_report", DEST, data_classification="INTERNAL", capability=_make_cap(), requested_cost=5.0, now=NOW)
    )
    assert ok.decision == "ALLOW"
    assert ok.matched_rule_id == "r-read"

    wrong_tenant = engine.evaluate(
        AuthorizationRequest(ACTOR, "tenant-beta", "report:q1", "read_report", DEST, data_classification="INTERNAL", capability=_make_cap(tenant_id="tenant-beta"), now=NOW)
    )
    assert wrong_tenant.decision == "DENY"

    # Irreversible action requires approval
    no_apr = engine.evaluate(
        AuthorizationRequest(ACTOR, "tenant-alpha", "account:treasury", "wire_transfer", DEST, data_classification="INTERNAL", capability=_make_cap(), now=NOW)
    )
    assert no_apr.decision == "DENY"

    valid_apr = HumanApproval("apr-99", "tenant-alpha", "cfo@example.com", "wire_transfer", "account:treasury", expires_at=NOW + 120)
    with_apr = engine.evaluate(
        AuthorizationRequest(ACTOR, "tenant-alpha", "account:treasury", "wire_transfer", DEST, data_classification="INTERNAL", capability=_make_cap(), approval=valid_apr, now=NOW)
    )
    assert with_apr.decision == "ALLOW"


def test_formal_policy_exceeds_rule_budget_and_classification():
    engine = FormalPolicyEngine()
    engine.activate_bundle(
        PolicyBundle(
            version="v1.2.0",
            description="Strict limits",
            rules=(PolicyRule("r-strict", "tenant-alpha", "read_report", "report:q1", "INTERNAL", False, 10.0),),
        )
    )
    too_secret = engine.evaluate(
        AuthorizationRequest(ACTOR, "tenant-alpha", "report:q1", "read_report", DEST, data_classification="RESTRICTED", capability=_make_cap(), now=NOW)
    )
    assert too_secret.decision == "DENY"

    too_costly = engine.evaluate(
        AuthorizationRequest(ACTOR, "tenant-alpha", "report:q1", "read_report", DEST, data_classification="INTERNAL", capability=_make_cap(), requested_cost=25.0, now=NOW)
    )
    assert too_costly.decision == "DENY"


def test_decision_engine_hard_constraints_override_low_risk(temp_workspace):
    import os

    de = DecisionEngine(db_path=os.path.join(temp_workspace, "decisions.db"))
    low_risk = {"risk_level": "LOW", "score": 5.0, "reason": "Nominal"}

    # Invalid identity always forces DENY even at LOW risk
    res_id = de.evaluate("req-1", "agent-a", "db", "read", low_risk, identity_result={"valid": False})
    assert res_id["decision"] == "DENY"
    assert res_id["soar_action"] == "RESTRICT"

    # Invalid capability always forces DENY
    res_cap = de.evaluate("req-2", "agent-a", "db", "read", low_risk, capability_result={"valid": False})
    assert res_cap["decision"] == "DENY"

    # OPA deny always forces DENY
    res_opa = de.evaluate(
        "req-3", "agent-a", "db", "drop", low_risk, opa_result={"allow": False, "deny_reasons": ["DIFC violation"]}
    )
    assert res_opa["decision"] == "DENY"

    # CRITICAL risk forces TERMINATE
    res_crit = de.evaluate("req-4", "agent-a", "db", "drop", {"risk_level": "CRITICAL", "score": 98.0, "reason": "Injection"})
    assert res_crit["decision"] == "DENY"
    assert res_crit["soar_action"] == "TERMINATE"

    # Clean LOW risk passes
    res_ok = de.evaluate(
        "req-5",
        "agent-a",
        "db",
        "read",
        low_risk,
        identity_result={"valid": True},
        capability_result={"valid": True},
        opa_result={"allow": True},
    )
    assert res_ok["decision"] == "ALLOW"
    assert res_ok["soar_action"] == "NONE"
