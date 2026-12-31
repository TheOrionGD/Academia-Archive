"""Formal Zero-Trust Authorization & Capability Policy Engine (no regex-based authz).

Answers all 9 canonical authorization questions on every decision:
  1. Who is acting?               (actor_id / holder_spiffe_id)
  2. For which tenant?            (tenant_id)
  3. Against which resource?      (resource)
  4. Using which capability?      (capability_id)
  5. For which action?            (action)
  6. With what data classification? (PUBLIC | INTERNAL | CONFIDENTIAL | RESTRICTED)
  7. Under which policy version?  (policy_version)
  8. With which approval?         (approval_id, required for irreversible actions)
  9. Within what budget?          (requested_cost vs remaining budget)
"""

from __future__ import annotations

import copy
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, FrozenSet, List, Optional, Set, Tuple

CLASSIFICATION_LEVELS: Dict[str, int] = {
    "PUBLIC": 1,
    "INTERNAL": 2,
    "CONFIDENTIAL": 3,
    "RESTRICTED": 4,
}

DEFAULT_IRREVERSIBLE_ACTIONS: FrozenSet[str] = frozenset({
    "delete_data",
    "delete_audit_log",
    "deploy_production",
    "transfer_funds",
    "terminate_agent",
    "revoke_root_ca",
    "disable_guardrails",
    "export_secrets",
})


@dataclass(frozen=True)
class PolicyCapability:
    """Explicit, time-limited, audience-bound, non-transferable capability."""

    capability_id: str
    tenant_id: str
    holder_spiffe_id: str
    audience: str
    allowed_actions: FrozenSet[str]
    allowed_resources: FrozenSet[str]
    max_data_classification: str = "INTERNAL"
    issued_at: float = field(default_factory=time.time)
    expires_at: float = field(default_factory=lambda: time.time() + 300.0)
    delegation_depth: int = 0
    max_delegation_depth: int = 2
    budget_limit: float = 100.0
    budget_used: float = 0.0
    revoked: bool = False


@dataclass(frozen=True)
class HumanApproval:
    """Explicit human approval record required for irreversible actions."""

    approval_id: str
    tenant_id: str
    approved_by: str
    action: str
    resource: str
    expires_at: float
    revoked: bool = False


@dataclass(frozen=True)
class PolicyRule:
    """Explicit allow rule (default deny — no matching rule means DENY)."""

    rule_id: str
    tenant_id: str
    action: str
    resource: str
    max_data_classification: str = "INTERNAL"
    requires_human_approval: bool = False
    max_cost: float = 100.0


@dataclass(frozen=True)
class PolicyBundle:
    """Immutable, versioned policy snapshot supporting simulation and rollback."""

    version: str
    rules: Tuple[PolicyRule, ...]
    description: str = ""
    max_delegation_depth: int = 2
    irreversible_actions: FrozenSet[str] = DEFAULT_IRREVERSIBLE_ACTIONS
    default_effect: str = "DENY"
    created_at: float = field(default_factory=time.time)


@dataclass(frozen=True)
class AuthorizationRequest:
    actor_id: str
    tenant_id: str
    resource: str
    action: str
    destination_workload_id: str
    data_classification: str = "INTERNAL"
    capability: Optional[PolicyCapability] = None
    approval: Optional[HumanApproval] = None
    requested_cost: float = 0.0
    now: Optional[float] = None


@dataclass(frozen=True)
class AuthorizationDecision:
    decision: str  # "ALLOW" or "DENY"
    policy_decision_id: str
    policy_version: str
    matched_rule_id: Optional[str]
    reasons: List[str]
    audit_answers: Dict[str, object]
    simulation: bool = False


class FormalPolicyEngine:
    """Thread-safe, default-deny, versioned policy engine with simulation & rollback."""

    def __init__(self, initial_bundle: Optional[PolicyBundle] = None):
        self._lock = threading.RLock()
        self._versions: Dict[str, PolicyBundle] = {}
        self._version_order: List[str] = []
        default_bundle = initial_bundle or PolicyBundle(
            version="v1.0.0",
            rules=(),
            description="Initial fail-closed default-deny baseline policy",
        )
        self._versions[default_bundle.version] = default_bundle
        self._version_order.append(default_bundle.version)
        self._active_version: str = default_bundle.version

    @property
    def active_bundle(self) -> PolicyBundle:
        with self._lock:
            return self._versions[self._active_version]

    def history(self) -> List[Dict[str, object]]:
        with self._lock:
            return [
                {
                    "version": v,
                    "active": v == self._active_version,
                    "rules_count": len(self._versions[v].rules),
                    "description": self._versions[v].description,
                    "default_effect": self._versions[v].default_effect,
                    "created_at": self._versions[v].created_at,
                }
                for v in self._version_order
            ]

    def activate_bundle(self, bundle: PolicyBundle) -> PolicyBundle:
        if bundle.default_effect != "DENY":
            raise ValueError("Only default_effect='DENY' policy bundles are permitted.")
        with self._lock:
            self._versions[bundle.version] = bundle
            if bundle.version not in self._version_order:
                self._version_order.append(bundle.version)
            self._active_version = bundle.version
            return bundle

    def rollback(self, target_version: str) -> PolicyBundle:
        with self._lock:
            if target_version not in self._versions:
                raise KeyError(f"Policy version '{target_version}' does not exist in history.")
            self._active_version = target_version
            return self._versions[target_version]

    def simulate(self, candidate_bundle: PolicyBundle, req: AuthorizationRequest) -> AuthorizationDecision:
        """Dry-run evaluation against a candidate policy bundle without activating it."""
        return self._evaluate_with_bundle(candidate_bundle, req, simulation=True)

    def evaluate(self, req: AuthorizationRequest) -> AuthorizationDecision:
        """Authoritative evaluation against the active policy version."""
        with self._lock:
            bundle = self._versions[self._active_version]
        return self._evaluate_with_bundle(bundle, req, simulation=False)

    def _evaluate_with_bundle(
        self,
        bundle: PolicyBundle,
        req: AuthorizationRequest,
        *,
        simulation: bool,
    ) -> AuthorizationDecision:
        now = req.now if req.now is not None else time.time()
        decision_id = f"pol_{uuid.uuid4().hex}"
        reasons: List[str] = []
        cap = req.capability
        approval = req.approval

        # Structured audit answering all 9 required questions
        audit_answers: Dict[str, object] = {
            "actor_id": req.actor_id,
            "tenant_id": req.tenant_id,
            "resource": req.resource,
            "capability_id": cap.capability_id if cap else None,
            "action": req.action,
            "data_classification": req.data_classification,
            "policy_version": bundle.version,
            "approval_id": approval.approval_id if approval else None,
            "budget": {
                "requested_cost": req.requested_cost,
                "limit": cap.budget_limit if cap else 0.0,
                "used": cap.budget_used if cap else 0.0,
                "remaining": round(max(0.0, cap.budget_limit - cap.budget_used), 6) if cap else 0.0,
            },
        }

        # 1. Explicit capability checks (no ambient authority)
        if cap is None:
            reasons.append("Missing capability: ambient authority is prohibited.")
        else:
            if cap.revoked:
                reasons.append(f"Capability '{cap.capability_id}' has been revoked.")
            if now < cap.issued_at:
                reasons.append(f"Capability '{cap.capability_id}' is not yet valid.")
            if now >= cap.expires_at:
                reasons.append(f"Capability '{cap.capability_id}' has expired.")
            if cap.tenant_id != req.tenant_id:
                reasons.append(
                    f"Tenant mismatch: capability tenant '{cap.tenant_id}' != request tenant '{req.tenant_id}'."
                )
            if cap.holder_spiffe_id != req.actor_id:
                reasons.append(
                    f"Non-transferable capability violation: holder '{cap.holder_spiffe_id}' != actor '{req.actor_id}'."
                )
            if cap.audience != req.destination_workload_id:
                reasons.append(
                    f"Audience mismatch: capability audience '{cap.audience}' != destination '{req.destination_workload_id}'."
                )
            effective_max_depth = min(cap.max_delegation_depth, bundle.max_delegation_depth)
            if cap.delegation_depth > effective_max_depth:
                reasons.append(
                    f"Delegation depth {cap.delegation_depth} exceeds maximum allowed {effective_max_depth}."
                )
            if req.action not in cap.allowed_actions:
                reasons.append(f"Action '{req.action}' not in capability allowed_actions.")
            if req.resource not in cap.allowed_resources:
                reasons.append(f"Resource '{req.resource}' not in capability allowed_resources.")
            if req.requested_cost < 0 or (cap.budget_used + req.requested_cost) > cap.budget_limit:
                reasons.append(
                    f"Budget exceeded: used={cap.budget_used} + cost={req.requested_cost} > limit={cap.budget_limit}."
                )

            req_cls_lvl = CLASSIFICATION_LEVELS.get(req.data_classification.upper(), 99)
            cap_cls_lvl = CLASSIFICATION_LEVELS.get(cap.max_data_classification.upper(), 0)
            if req_cls_lvl > cap_cls_lvl:
                reasons.append(
                    f"Data classification '{req.data_classification}' exceeds capability clearance '{cap.max_data_classification}'."
                )

        # 2. Explicit allow rule lookup (DEFAULT DENY)
        matched_rule: Optional[PolicyRule] = None
        for rule in bundle.rules:
            if (
                rule.tenant_id == req.tenant_id
                and rule.action == req.action
                and rule.resource == req.resource
            ):
                matched_rule = rule
                break

        if matched_rule is None:
            reasons.append(
                f"Default deny: no explicit allow rule for tenant='{req.tenant_id}', action='{req.action}', resource='{req.resource}'."
            )
        else:
            req_cls_lvl = CLASSIFICATION_LEVELS.get(req.data_classification.upper(), 99)
            rule_cls_lvl = CLASSIFICATION_LEVELS.get(matched_rule.max_data_classification.upper(), 0)
            if req_cls_lvl > rule_cls_lvl:
                reasons.append(
                    f"Data classification '{req.data_classification}' exceeds rule clearance '{matched_rule.max_data_classification}'."
                )
            if req.requested_cost > matched_rule.max_cost:
                reasons.append(
                    f"Requested cost {req.requested_cost} exceeds rule max_cost {matched_rule.max_cost}."
                )

        # 3. Human approval enforcement for irreversible actions
        needs_approval = req.action in bundle.irreversible_actions or (
            matched_rule is not None and matched_rule.requires_human_approval
        )
        if needs_approval:
            if approval is None:
                reasons.append(f"Human approval required for irreversible action '{req.action}'.")
            else:
                if approval.revoked:
                    reasons.append(f"Human approval '{approval.approval_id}' has been revoked.")
                if now >= approval.expires_at:
                    reasons.append(f"Human approval '{approval.approval_id}' has expired.")
                if (
                    approval.tenant_id != req.tenant_id
                    or approval.action != req.action
                    or approval.resource != req.resource
                ):
                    reasons.append("Human approval scope does not match request tenant/action/resource.")

        allowed = len(reasons) == 0 and matched_rule is not None
        return AuthorizationDecision(
            decision="ALLOW" if allowed else "DENY",
            policy_decision_id=decision_id,
            policy_version=bundle.version,
            matched_rule_id=matched_rule.rule_id if matched_rule else None,
            reasons=reasons if not allowed else [f"Allowed by rule '{matched_rule.rule_id}'." if matched_rule is not None else "Allowed."],
            audit_answers=audit_answers,
            simulation=simulation,
        )
