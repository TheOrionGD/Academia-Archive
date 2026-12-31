"""walmerklx-policy (:8102) — Formal Default-Deny Authorization, Capabilities, Simulation & Rollback."""

from __future__ import annotations

import json
import logging
import os
import sys
import time
import uuid
from typing import Any, Dict, List, Optional, Set

from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.normpath(os.path.join(_HERE, ".."))
for _p in (_REPO_ROOT, _HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from opaf.authorization_engine import (
    AuthorizationRequest,
    DEFAULT_IRREVERSIBLE_ACTIONS,
    FormalPolicyEngine,
    HumanApproval,
    PolicyBundle,
    PolicyCapability,
    PolicyRule,
)
from walmerklx_platform.common.auth import (
    AuthPrincipal,
    enforce_tenant_boundary,
    require_principal,
    require_scope,
)
from walmerklx_platform.common.observability import (
    EventCategory,
    log_event,
    record_policy_decision,
    trace_span,
)
from walmerklx_platform.common.service_runtime import create_service_app

_LOGGER = logging.getLogger("walmerklx-policy")

_POLICIES_DIR = os.path.join(_HERE, "policies")
_REGO_FILES = (
    [f for f in os.listdir(_POLICIES_DIR) if f.endswith(".rego")]
    if os.path.isdir(_POLICIES_DIR)
    else []
)
_TOOL_REGISTRY_PATH = os.path.join(_POLICIES_DIR, "tool_registry.json")
_TOOL_REGISTRY: Dict[str, Any] = {}
if os.path.exists(_TOOL_REGISTRY_PATH):
    with open(_TOOL_REGISTRY_PATH, "r", encoding="utf-8") as _f:
        _TOOL_REGISTRY = json.load(_f)

_DEFAULT_DENY_ACTIONS: Set[str] = {"delete_audit_log", "disable_guardrails", "bypass_policy", "exec_shell"}
_TENANT_POLICIES: Dict[str, Dict[str, Any]] = {}
_FORMAL_ENGINE = FormalPolicyEngine()

app = create_service_app(
    service_name="walmerklx-policy",
    description="Formal default-deny authorization engine with versioned policies, simulation, and rollback",
    readiness_check=lambda: {
        "policy_engine": True,
        "default_deny_active": _FORMAL_ENGINE.active_bundle.default_effect == "DENY",
        "rego_policies_loaded": len(_REGO_FILES) > 0,
        "tool_registry_loaded": len(_TOOL_REGISTRY) > 0,
    },
)


class PolicyDecisionRequest(BaseModel):
    tenant_id: str
    agent_id: str
    action: str
    resource: str
    risk_score: float = 0.0
    context: Dict[str, Any] = {}


class TenantPolicyUpdate(BaseModel):
    tenant_id: str
    max_risk_score: float = 0.7
    blocked_actions: List[str] = []


class CapabilityPayload(BaseModel):
    capability_id: str
    tenant_id: str
    holder_spiffe_id: str
    audience: str
    allowed_actions: List[str]
    allowed_resources: List[str]
    max_data_classification: str = "INTERNAL"
    issued_at: float
    expires_at: float
    delegation_depth: int = 0
    max_delegation_depth: int = 2
    budget_limit: float = 100.0
    budget_used: float = 0.0
    revoked: bool = False


class ApprovalPayload(BaseModel):
    approval_id: str
    tenant_id: str
    approved_by: str
    action: str
    resource: str
    expires_at: float
    revoked: bool = False


class FormalAuthzPayload(BaseModel):
    actor_id: str
    tenant_id: str
    resource: str
    action: str
    destination_workload_id: str
    data_classification: str = "INTERNAL"
    capability: Optional[CapabilityPayload] = None
    approval: Optional[ApprovalPayload] = None
    requested_cost: float = 0.0


class RulePayload(BaseModel):
    rule_id: str
    tenant_id: str
    action: str
    resource: str
    max_data_classification: str = "INTERNAL"
    requires_human_approval: bool = False
    max_cost: float = 100.0


class BundlePayload(BaseModel):
    version: str
    description: str = ""
    max_delegation_depth: int = Field(default=2, ge=0, le=5)
    rules: List[RulePayload] = []


class SimulateRequest(BaseModel):
    candidate_bundle: BundlePayload
    request: FormalAuthzPayload


class RollbackRequest(BaseModel):
    target_version: str


def _to_bundle(p: BundlePayload) -> PolicyBundle:
    return PolicyBundle(
        version=p.version,
        description=p.description,
        max_delegation_depth=p.max_delegation_depth,
        rules=tuple(
            PolicyRule(
                rule_id=r.rule_id,
                tenant_id=r.tenant_id,
                action=r.action,
                resource=r.resource,
                max_data_classification=r.max_data_classification,
                requires_human_approval=r.requires_human_approval,
                max_cost=r.max_cost,
            )
            for r in p.rules
        ),
        irreversible_actions=DEFAULT_IRREVERSIBLE_ACTIONS,
        default_effect="DENY",
    )


def _to_authz_req(p: FormalAuthzPayload) -> AuthorizationRequest:
    cap = None
    if p.capability is not None:
        cap = PolicyCapability(
            capability_id=p.capability.capability_id,
            tenant_id=p.capability.tenant_id,
            holder_spiffe_id=p.capability.holder_spiffe_id,
            audience=p.capability.audience,
            allowed_actions=frozenset(p.capability.allowed_actions),
            allowed_resources=frozenset(p.capability.allowed_resources),
            max_data_classification=p.capability.max_data_classification,
            issued_at=p.capability.issued_at,
            expires_at=p.capability.expires_at,
            delegation_depth=p.capability.delegation_depth,
            max_delegation_depth=p.capability.max_delegation_depth,
            budget_limit=p.capability.budget_limit,
            budget_used=p.capability.budget_used,
            revoked=p.capability.revoked,
        )
    approval = None
    if p.approval is not None:
        approval = HumanApproval(
            approval_id=p.approval.approval_id,
            tenant_id=p.approval.tenant_id,
            approved_by=p.approval.approved_by,
            action=p.approval.action,
            resource=p.approval.resource,
            expires_at=p.approval.expires_at,
            revoked=p.approval.revoked,
        )
    return AuthorizationRequest(
        actor_id=p.actor_id,
        tenant_id=p.tenant_id,
        resource=p.resource,
        action=p.action,
        destination_workload_id=p.destination_workload_id,
        data_classification=p.data_classification,
        capability=cap,
        approval=approval,
        requested_cost=p.requested_cost,
    )


@app.post("/v1/authorize")
def authorize_action(
    req: PolicyDecisionRequest,
    principal: AuthPrincipal = Depends(require_principal),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    start = time.perf_counter()
    with trace_span(
        "walmerklx.policy.decision",
        attributes={
            "walmerklx.tenant_id": req.tenant_id,
            "walmerklx.agent_id": req.agent_id,
            "walmerklx.policy.action": req.action,
            "walmerklx.policy.resource": req.resource,
        },
    ) as span:
        tenant_policy = _TENANT_POLICIES.get(req.tenant_id, {})
        blocked = _DEFAULT_DENY_ACTIONS | set(tenant_policy.get("blocked_actions", []))
        max_risk = float(tenant_policy.get("max_risk_score", 0.7))
        policy_version = _FORMAL_ENGINE.active_bundle.version
        decision_id = f"pol_{uuid.uuid4().hex}"

        if req.action in blocked:
            result = {
                "decision": "DENY",
                "policy_decision_id": decision_id,
                "policy_version": policy_version,
                "reason": f"Action '{req.action}' is explicitly denied by policy.",
                "tenant_id": req.tenant_id,
                "fail_closed": True,
                "rego_policies": sorted(_REGO_FILES),
            }
        elif req.risk_score > max_risk:
            result = {
                "decision": "DENY",
                "policy_decision_id": decision_id,
                "policy_version": policy_version,
                "reason": f"Risk score {req.risk_score:.2f} exceeds tenant threshold {max_risk:.2f}.",
                "tenant_id": req.tenant_id,
                "fail_closed": True,
            }
        else:
            result = {
                "decision": "ALLOW",
                "policy_decision_id": decision_id,
                "policy_version": policy_version,
                "reason": "Action permitted under tenant policy.",
                "tenant_id": req.tenant_id,
                "evaluated_by": "walmerklx-policy",
                "rego_policies_count": len(_REGO_FILES),
            }
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        span.set_attribute("walmerklx.policy.decision", result["decision"])
        span.set_attribute("walmerklx.policy.latency_ms", round(elapsed_ms, 3))
        record_policy_decision(
            decision=result["decision"],
            latency_ms=elapsed_ms,
            tenant_id=req.tenant_id,
            policy_version=policy_version,
        )
        log_event(
            _LOGGER,
            category=EventCategory.POLICY_DECISION,
            event_name=f"policy.{result['decision'].lower()}",
            message=f"Policy {result['decision']} for action={req.action}",
            tenant_id=req.tenant_id,
            agent_id=req.agent_id,
            attributes={
                "policy_decision_id": decision_id,
                "policy_version": policy_version,
                "action": req.action,
                "decision": result["decision"],
                "latency_ms": round(elapsed_ms, 3),
            },
        )
        return result


@app.post("/v1/authorize/formal")
def authorize_formal(
    req: FormalAuthzPayload,
    principal: AuthPrincipal = Depends(require_principal),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    start = time.perf_counter()
    with trace_span(
        "walmerklx.policy.decision",
        attributes={
            "walmerklx.tenant_id": req.tenant_id,
            "walmerklx.agent_id": req.actor_id,
            "walmerklx.policy.mode": "formal",
            "walmerklx.policy.action": req.action,
        },
    ) as span:
        result = _FORMAL_ENGINE.evaluate(_to_authz_req(req))
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        decision = str(getattr(result, "decision", "DENY"))
        span.set_attribute("walmerklx.policy.decision", decision)
        record_policy_decision(
            decision=decision,
            latency_ms=elapsed_ms,
            tenant_id=req.tenant_id,
            policy_version=_FORMAL_ENGINE.active_bundle.version,
        )
        return result.__dict__


@app.post("/v1/policies/simulate")
def simulate_policy(
    body: SimulateRequest,
    principal: AuthPrincipal = Depends(require_scope("policy:write")),
):
    enforce_tenant_boundary(principal, body.request.tenant_id)
    result = _FORMAL_ENGINE.simulate(_to_bundle(body.candidate_bundle), _to_authz_req(body.request))
    return result.__dict__


@app.post("/v1/policies/bundles")
def activate_policy_bundle(
    body: BundlePayload,
    principal: AuthPrincipal = Depends(require_scope("policy:write")),
):
    bundle = _FORMAL_ENGINE.activate_bundle(_to_bundle(body))
    return {"activated": True, "version": bundle.version, "rules_count": len(bundle.rules)}


@app.post("/v1/policies/rollback")
def rollback_policy(
    body: RollbackRequest,
    principal: AuthPrincipal = Depends(require_scope("policy:write")),
):
    try:
        bundle = _FORMAL_ENGINE.rollback(body.target_version)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"rolled_back": True, "active_version": bundle.version}


@app.get("/v1/policies/versions")
def list_policy_versions(principal: AuthPrincipal = Depends(require_principal)):
    return {
        "active_version": _FORMAL_ENGINE.active_bundle.version,
        "versions": _FORMAL_ENGINE.history(),
    }


@app.get("/v1/policies/{tenant_id}")
def get_tenant_policy(
    tenant_id: str,
    principal: AuthPrincipal = Depends(require_principal),
):
    enforce_tenant_boundary(principal, tenant_id)
    policy = _TENANT_POLICIES.get(tenant_id, {"max_risk_score": 0.7, "blocked_actions": []})
    return {
        "tenant_id": tenant_id,
        "default_effect": "DENY",
        "active_policy_version": _FORMAL_ENGINE.active_bundle.version,
        "rego_files": sorted(_REGO_FILES),
        "tool_registry_count": len(_TOOL_REGISTRY),
        "policy": policy,
    }


@app.put("/v1/policies/{tenant_id}")
def update_tenant_policy(
    tenant_id: str,
    body: TenantPolicyUpdate,
    principal: AuthPrincipal = Depends(require_scope("policy:write")),
):
    enforce_tenant_boundary(principal, tenant_id)
    _TENANT_POLICIES[tenant_id] = {
        "max_risk_score": body.max_risk_score,
        "blocked_actions": list(body.blocked_actions),
    }
    return {"tenant_id": tenant_id, "updated": True, "policy": _TENANT_POLICIES[tenant_id]}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8102")))
