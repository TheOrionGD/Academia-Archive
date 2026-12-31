"""Unit tests for Walmerklx formal default-deny authorization model (ASVS 5.0 aligned)."""

from __future__ import annotations

import os
import sys
import time

import pytest

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
POLICY_DIR = os.path.join(REPO_ROOT, "walmerklx-policy")
for _p in (REPO_ROOT, POLICY_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from opaf.authorization_engine import (
    AuthorizationRequest,
    FormalPolicyEngine,
    HumanApproval,
    PolicyBundle,
    PolicyCapability,
    PolicyRule,
)

NOW = 1_700_000_000.0
ACTOR = "spiffe://prod.walmerklx.internal/agent/finance_agent"
OTHER_ACTOR = "spiffe://prod.walmerklx.internal/agent/rogue_agent"
DEST = "spiffe://prod.walmerklx.internal/service/walmerklx-tool-gateway"
OTHER_DEST = "spiffe://prod.walmerklx.internal/service/other-service"


def _cap(
    *,
    capability_id: str = "cap_001",
    tenant_id: str = "tenant-alpha",
    holder_spiffe_id: str = ACTOR,
    audience: str = DEST,
    allowed_actions: frozenset[str] = frozenset({"read_ledger", "delete_data"}),
    allowed_resources: frozenset[str] = frozenset({"ledger:q4"}),
    max_data_classification: str = "CONFIDENTIAL",
    issued_at: float = NOW - 60,
    expires_at: float = NOW + 300,
    delegation_depth: int = 1,
    max_delegation_depth: int = 2,
    budget_limit: float = 50.0,
    budget_used: float = 10.0,
    revoked: bool = False,
) -> PolicyCapability:
    return PolicyCapability(
        capability_id=capability_id,
        tenant_id=tenant_id,
        holder_spiffe_id=holder_spiffe_id,
        audience=audience,
        allowed_actions=allowed_actions,
        allowed_resources=allowed_resources,
        max_data_classification=max_data_classification,
        issued_at=issued_at,
        expires_at=expires_at,
        delegation_depth=delegation_depth,
        max_delegation_depth=max_delegation_depth,
        budget_limit=budget_limit,
        budget_used=budget_used,
        revoked=revoked,
    )


def _engine_with_rules() -> FormalPolicyEngine:
    eng = FormalPolicyEngine()
    eng.activate_bundle(
        PolicyBundle(
            version="v2.0.0",
            description="Allow read_ledger and approved delete_data",
            rules=(
                PolicyRule("r1", "tenant-alpha", "read_ledger", "ledger:q4", "CONFIDENTIAL", False, 20.0),
                PolicyRule("r2", "tenant-alpha", "delete_data", "ledger:q4", "CONFIDENTIAL", True, 20.0),
            ),
        )
    )
    return eng


def test_default_deny_when_no_rule_matches():
    eng = FormalPolicyEngine()  # v1.0.0 has zero rules
    res = eng.evaluate(
        AuthorizationRequest(
            actor_id=ACTOR,
            tenant_id="tenant-alpha",
            resource="ledger:q4",
            action="read_ledger",
            destination_workload_id=DEST,
            capability=_cap(),
            now=NOW,
        )
    )
    assert res.decision == "DENY"
    assert res.policy_version == "v1.0.0"
    assert any("Default deny" in r for r in res.reasons)
    # All 9 canonical audit answers present
    assert set(res.audit_answers.keys()) == {
        "actor_id",
        "tenant_id",
        "resource",
        "capability_id",
        "action",
        "data_classification",
        "policy_version",
        "approval_id",
        "budget",
    }


def test_valid_request_allowed_with_policy_version_and_audit_answers():
    eng = _engine_with_rules()
    res = eng.evaluate(
        AuthorizationRequest(
            actor_id=ACTOR,
            tenant_id="tenant-alpha",
            resource="ledger:q4",
            action="read_ledger",
            destination_workload_id=DEST,
            data_classification="CONFIDENTIAL",
            capability=_cap(),
            requested_cost=5.0,
            now=NOW,
        )
    )
    assert res.decision == "ALLOW"
    assert res.policy_version == "v2.0.0"
    assert res.matched_rule_id == "r1"
    assert res.policy_decision_id.startswith("pol_")
    budget_info = res.audit_answers["budget"]
    assert isinstance(budget_info, dict)
    assert budget_info["remaining"] == 40.0


def test_time_limited_non_transferable_audience_and_delegation_enforcement():
    eng = _engine_with_rules()

    # Expired capability
    expired = eng.evaluate(AuthorizationRequest(ACTOR, "tenant-alpha", "ledger:q4", "read_ledger", DEST, capability=_cap(expires_at=NOW - 1), now=NOW))
    assert expired.decision == "DENY"
    assert any("expired" in r for r in expired.reasons)

    # Revoked capability
    revoked = eng.evaluate(AuthorizationRequest(ACTOR, "tenant-alpha", "ledger:q4", "read_ledger", DEST, capability=_cap(revoked=True), now=NOW))
    assert revoked.decision == "DENY"

    # Non-transferable holder mismatch
    stolen = eng.evaluate(AuthorizationRequest(OTHER_ACTOR, "tenant-alpha", "ledger:q4", "read_ledger", DEST, capability=_cap(), now=NOW))
    assert stolen.decision == "DENY"
    assert any("Non-transferable" in r for r in stolen.reasons)

    # Audience mismatch
    wrong_aud = eng.evaluate(AuthorizationRequest(ACTOR, "tenant-alpha", "ledger:q4", "read_ledger", OTHER_DEST, capability=_cap(), now=NOW))
    assert wrong_aud.decision == "DENY"
    assert any("Audience mismatch" in r for r in wrong_aud.reasons)

    # Delegation depth exceeded
    too_deep = eng.evaluate(AuthorizationRequest(ACTOR, "tenant-alpha", "ledger:q4", "read_ledger", DEST, capability=_cap(delegation_depth=3), now=NOW))
    assert too_deep.decision == "DENY"
    assert any("Delegation depth" in r for r in too_deep.reasons)


def test_data_classification_and_budget_enforcement():
    eng = _engine_with_rules()

    too_secret = eng.evaluate(
        AuthorizationRequest(ACTOR, "tenant-alpha", "ledger:q4", "read_ledger", DEST, data_classification="RESTRICTED", capability=_cap(), now=NOW)
    )
    assert too_secret.decision == "DENY"
    assert any("Data classification" in r for r in too_secret.reasons)

    over_budget = eng.evaluate(
        AuthorizationRequest(ACTOR, "tenant-alpha", "ledger:q4", "read_ledger", DEST, capability=_cap(budget_used=45.0, budget_limit=50.0), requested_cost=10.0, now=NOW)
    )
    assert over_budget.decision == "DENY"
    assert any("Budget exceeded" in r for r in over_budget.reasons)


def test_irreversible_action_requires_valid_human_approval():
    eng = _engine_with_rules()

    no_approval = eng.evaluate(
        AuthorizationRequest(ACTOR, "tenant-alpha", "ledger:q4", "delete_data", DEST, capability=_cap(), now=NOW)
    )
    assert no_approval.decision == "DENY"
    assert any("Human approval required" in r for r in no_approval.reasons)

    expired_approval = HumanApproval("apr_1", "tenant-alpha", "ciso@example.com", "delete_data", "ledger:q4", expires_at=NOW - 5)
    assert eng.evaluate(AuthorizationRequest(ACTOR, "tenant-alpha", "ledger:q4", "delete_data", DEST, capability=_cap(), approval=expired_approval, now=NOW)).decision == "DENY"

    valid_approval = HumanApproval("apr_2", "tenant-alpha", "ciso@example.com", "delete_data", "ledger:q4", expires_at=NOW + 600)
    ok = eng.evaluate(AuthorizationRequest(ACTOR, "tenant-alpha", "ledger:q4", "delete_data", DEST, capability=_cap(), approval=valid_approval, now=NOW))
    assert ok.decision == "ALLOW"
    assert ok.audit_answers["approval_id"] == "apr_2"


def test_policy_simulation_and_rollback():
    eng = _engine_with_rules()
    assert eng.active_bundle.version == "v2.0.0"

    # Simulate candidate v3.0.0 (restrictive empty bundle) without activating it
    candidate = PolicyBundle(version="v3.0.0-sim", rules=(), description="Dry run lockdown")
    sim_res = eng.simulate(
        candidate,
        AuthorizationRequest(ACTOR, "tenant-alpha", "ledger:q4", "read_ledger", DEST, capability=_cap(), now=NOW),
    )
    assert sim_res.simulation is True
    assert sim_res.policy_version == "v3.0.0-sim"
    assert sim_res.decision == "DENY"
    # Active version remains unchanged!
    assert eng.active_bundle.version == "v2.0.0"

    # Rollback to v1.0.0 (default deny)
    eng.rollback("v1.0.0")
    assert eng.active_bundle.version == "v1.0.0"
    after_rb = eng.evaluate(AuthorizationRequest(ACTOR, "tenant-alpha", "ledger:q4", "read_ledger", DEST, capability=_cap(), now=NOW))
    assert after_rb.decision == "DENY"
    assert after_rb.policy_version == "v1.0.0"
