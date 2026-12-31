"""walmerklx-admin-api (:8108) — Privileged Control Plane wired to real SOAROrchestrator."""

from __future__ import annotations

import os
import sys
import time
from typing import Any, Dict

from fastapi import Depends
from pydantic import BaseModel

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.normpath(os.path.join(_HERE, ".."))
for _p in (_REPO_ROOT, _HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from soar.response import SOAROrchestrator
from walmerklx_platform.common.auth import AuthPrincipal, enforce_tenant_boundary, require_scope
from walmerklx_platform.common.service_runtime import create_service_app

# Tenant-isolated SOAROrchestrator instances
_TENANT_SOAR: Dict[str, SOAROrchestrator] = {}


def _get_soar(tenant_id: str) -> SOAROrchestrator:
    if tenant_id not in _TENANT_SOAR:
        _TENANT_SOAR[tenant_id] = SOAROrchestrator()
    return _TENANT_SOAR[tenant_id]


app = create_service_app(
    service_name="walmerklx-admin-api",
    description="Privileged admin control plane wired to SOAROrchestrator (strict server-side admin RBAC)",
    readiness_check=lambda: {"admin_rbac_enforced": True, "soar_engine_ready": True},
)


class QuarantineRequest(BaseModel):
    tenant_id: str
    agent_id: str
    reason: str = "operator_quarantine"


class SoarExecuteRequest(BaseModel):
    tenant_id: str
    action: str
    agent_id: str
    reason: str = "policy_response"
    context: Dict[str, Any] = {}


@app.post("/v1/soar/quarantine")
def quarantine_agent(
    req: QuarantineRequest,
    principal: AuthPrincipal = Depends(require_scope("admin:soar")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    orchestrator = _get_soar(req.tenant_id)
    orchestrator.quarantine_agent(req.agent_id, reason=req.reason)
    return {
        "quarantined": orchestrator.is_quarantined(req.agent_id),
        "tenant_id": req.tenant_id,
        "agent_id": req.agent_id,
        "reason": req.reason,
        "executed_by": principal.sub,
        "timestamp": time.time(),
    }


@app.post("/v1/soar/release")
def release_agent(
    req: QuarantineRequest,
    principal: AuthPrincipal = Depends(require_scope("admin:soar")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    orchestrator = _get_soar(req.tenant_id)
    orchestrator.release_agent(req.agent_id)
    return {
        "quarantined": orchestrator.is_quarantined(req.agent_id),
        "tenant_id": req.tenant_id,
        "agent_id": req.agent_id,
        "executed_by": principal.sub,
        "timestamp": time.time(),
    }


@app.post("/v1/soar/execute")
def execute_soar_action(
    req: SoarExecuteRequest,
    principal: AuthPrincipal = Depends(require_scope("admin:soar")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    orchestrator = _get_soar(req.tenant_id)
    ctx = {**req.context, "reason": req.reason}
    return orchestrator.execute_response(action=req.action, agent_id=req.agent_id, context=ctx)


@app.get("/v1/soar/quarantined/{tenant_id}")
def list_quarantined(
    tenant_id: str,
    principal: AuthPrincipal = Depends(require_scope("admin:read")),
):
    enforce_tenant_boundary(principal, tenant_id)
    orchestrator = _get_soar(tenant_id)
    return {
        "tenant_id": tenant_id,
        "quarantined_agents": sorted(orchestrator.get_quarantined_agents()),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8108")))
