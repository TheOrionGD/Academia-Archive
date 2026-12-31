"""walmerklx-tool-gateway (:8104) — Sandboxed Tool Allowlist, Autonomy Profiles & Dual Control."""

from __future__ import annotations

import json
import logging
import os
import sys
import time
from typing import Any, Dict, Optional

from fastapi import Depends, HTTPException
from pydantic import BaseModel

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.normpath(os.path.join(_HERE, ".."))
for _p in (_REPO_ROOT, _HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from autonomy_control import (
    ApprovalRecord,
    AutonomyToolExecutor,
    AutonomyViolationError,
    HIGH_RISK_CATEGORIES,
    ToolInvocationRequest,
)
from walmerklx_platform.common.auth import AuthPrincipal, enforce_tenant_boundary, require_principal, require_scope
from walmerklx_platform.common.observability import (
    EventCategory,
    log_event,
    record_tool_invocation,
    trace_span,
)
from walmerklx_platform.common.service_runtime import create_service_app

_LOGGER = logging.getLogger("walmerklx-tool-gateway")

_TOOL_REGISTRY_PATH = os.path.join(_REPO_ROOT, "walmerklx-policy", "policies", "tool_registry.json")


def _load_tools() -> Dict[str, Any]:
    if not os.path.exists(_TOOL_REGISTRY_PATH):
        return {}
    with open(_TOOL_REGISTRY_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, dict) else {}


TOOL_REGISTRY = _load_tools()
EXECUTOR = AutonomyToolExecutor()

app = create_service_app(
    service_name="walmerklx-tool-gateway",
    description="Tool execution gateway with autonomy profiles, schema/SSRF/FS/shell guards, idempotency, dry-run & dual control",
    readiness_check=lambda: {
        "tool_registry_loaded": len(TOOL_REGISTRY) > 0,
        "autonomy_contracts_loaded": len(EXECUTOR.contracts) > 0,
        "agent_profiles_loaded": len(EXECUTOR.profiles) > 0,
    },
)


class ToolInvokePayload(BaseModel):
    tenant_id: str
    agent_id: str
    tool_name: str
    arguments: Dict[str, Any] = {}
    estimated_cost: float = 0.0
    idempotency_key: Optional[str] = None
    dry_run: bool = False
    policy_decision_id: Optional[str] = None
    human_approval_id: Optional[str] = None
    workflow_id: Optional[str] = None


class RollbackPayload(BaseModel):
    tenant_id: str
    invocation_id: str


class ApprovalRegisterPayload(BaseModel):
    approval_id: str
    kind: str  # "policy" | "human" | "workflow"
    tenant_id: str
    tool_name: str
    expires_at: float
    actor: str = ""
    revoked: bool = False


@app.get("/v1/tools")
def list_approved_tools(principal: AuthPrincipal = Depends(require_principal)):
    return {
        "tenant_id": principal.tenant_id,
        "registry_tools": sorted(TOOL_REGISTRY.keys()),
        "high_risk_categories": sorted(HIGH_RISK_CATEGORIES),
        "contracts": {
            name: {
                "category": c.category,
                "is_mutation": c.is_mutation,
                "risk_level": c.risk_level,
                "input_schema": {
                    k: {
                        "type": v.field_type,
                        "required": v.required,
                        "min_length": v.min_length,
                        "max_length": v.max_length,
                        "min_value": v.min_value,
                        "max_value": v.max_value,
                        "enum_values": list(v.enum_values),
                    }
                    for k, v in c.input_schema.items()
                },
                "output_schema": {k: {"type": v.field_type, "required": v.required} for k, v in c.output_schema.items()},
                "limits": c.limits.__dict__,
                "allowed_fs_prefixes": list(c.allowed_fs_prefixes),
                "resource_prefixes": list(c.resource_prefixes),
                "supports_dry_run": c.supports_dry_run,
                "compensating_action": c.compensating_action,
            }
            for name, c in EXECUTOR.contracts.items()
        },
    }


@app.get("/v1/autonomy/profiles")
def list_autonomy_profiles(principal: AuthPrincipal = Depends(require_principal)):
    return {
        "tenant_id": principal.tenant_id,
        "profiles": {
            aid: {
                "level": p.level.value,
                "max_risk_level": p.max_risk_level,
                "max_cost_per_call": p.max_cost_per_call,
                "allowed_categories": sorted(p.allowed_categories),
                "max_total_cost": p.max_total_cost,
                "max_calls": p.max_calls,
            }
            for aid, p in EXECUTOR.profiles.items()
        },
    }


@app.post("/v1/autonomy/approvals")
def register_approval(
    req: ApprovalRegisterPayload,
    principal: AuthPrincipal = Depends(require_scope("policy:write")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    if req.kind not in ("policy", "human", "workflow"):
        raise HTTPException(status_code=422, detail="kind must be 'policy', 'human', or 'workflow'.")
    EXECUTOR.register_approval(
        ApprovalRecord(
            approval_id=req.approval_id,
            kind=req.kind,
            tenant_id=req.tenant_id,
            tool_name=req.tool_name,
            expires_at=req.expires_at,
            actor=req.actor or principal.sub,
            revoked=req.revoked,
        )
    )
    return {"registered": True, "approval_id": req.approval_id, "kind": req.kind, "tenant_id": req.tenant_id}


@app.post("/v1/tools/invoke")
def invoke_tool(
    req: ToolInvokePayload,
    principal: AuthPrincipal = Depends(require_scope("tools:invoke")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    start = time.perf_counter()
    with trace_span(
        "walmerklx.tool.call",
        attributes={
            "walmerklx.tenant_id": req.tenant_id,
            "walmerklx.agent_id": req.agent_id,
            "walmerklx.tool.name": req.tool_name,
            "walmerklx.tool.dry_run": req.dry_run,
        },
    ) as span:
        try:
            result = EXECUTOR.invoke(
                ToolInvocationRequest(
                    tenant_id=req.tenant_id,
                    agent_id=req.agent_id,
                    tool_name=req.tool_name,
                    arguments=req.arguments,
                    estimated_cost=req.estimated_cost,
                    idempotency_key=req.idempotency_key,
                    dry_run=req.dry_run,
                    policy_decision_id=req.policy_decision_id,
                    human_approval_id=req.human_approval_id,
                    workflow_id=req.workflow_id,
                )
            )
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            span.set_attribute("walmerklx.tool.latency_ms", round(elapsed_ms, 3))
            record_tool_invocation(
                tenant_id=req.tenant_id,
                agent_id=req.agent_id,
                tool_name=req.tool_name,
                latency_ms=elapsed_ms,
                timed_out=False,
            )
            log_event(
                _LOGGER,
                category=EventCategory.TOOL_EXECUTION,
                event_name="tool.invoke.ok",
                message=f"Tool '{req.tool_name}' executed",
                tenant_id=req.tenant_id,
                agent_id=req.agent_id,
                attributes={"tool_name": req.tool_name, "latency_ms": round(elapsed_ms, 3), "dry_run": req.dry_run},
            )
            return result
        except AutonomyViolationError as exc:
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            timed_out = "timeout" in str(exc).lower()
            record_tool_invocation(
                tenant_id=req.tenant_id,
                agent_id=req.agent_id,
                tool_name=req.tool_name,
                latency_ms=elapsed_ms,
                timed_out=timed_out,
            )
            if timed_out:
                log_event(
                    _LOGGER,
                    level=logging.WARNING,
                    category=EventCategory.SANDBOX_TIMEOUT,
                    event_name="tool.sandbox.timeout",
                    message=f"Tool '{req.tool_name}' timed out in sandbox",
                    tenant_id=req.tenant_id,
                    agent_id=req.agent_id,
                    attributes={"tool_name": req.tool_name, "latency_ms": round(elapsed_ms, 3)},
                )
            raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@app.post("/v1/tools/rollback")
def rollback_tool_invocation(
    req: RollbackPayload,
    principal: AuthPrincipal = Depends(require_scope("tools:invoke")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    try:
        return EXECUTOR.rollback(req.tenant_id, req.invocation_id)
    except AutonomyViolationError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@app.get("/v1/tools/invocations/{tenant_id}/verify")
def verify_invocations_chain(
    tenant_id: str,
    principal: AuthPrincipal = Depends(require_principal),
):
    enforce_tenant_boundary(principal, tenant_id)
    items = EXECUTOR.list_invocations(tenant_id)
    return {
        "tenant_id": tenant_id,
        "valid": EXECUTOR.verify_audit_chain(tenant_id),
        "events_checked": len(items),
    }


@app.get("/v1/tools/invocations/{tenant_id}/{invocation_id}")
def get_single_invocation(
    tenant_id: str,
    invocation_id: str,
    principal: AuthPrincipal = Depends(require_principal),
):
    enforce_tenant_boundary(principal, tenant_id)
    try:
        return EXECUTOR.get_invocation(tenant_id, invocation_id)
    except AutonomyViolationError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@app.get("/v1/tools/invocations/{tenant_id}")
def get_invocations(
    tenant_id: str,
    principal: AuthPrincipal = Depends(require_principal),
):
    enforce_tenant_boundary(principal, tenant_id)
    items = EXECUTOR.list_invocations(tenant_id)
    return {"tenant_id": tenant_id, "count": len(items), "invocations": items}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8104")))
