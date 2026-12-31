"""walmerklx-agent-orchestrator (:8103) — Swarm Registry & Workflow Orchestration."""

from __future__ import annotations

import os
import sys
import uuid
from typing import Any, Dict, List

from fastapi import Depends, HTTPException
from pydantic import BaseModel

_REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from walmerklx_platform.common.auth import AuthPrincipal, enforce_tenant_boundary, require_principal, require_scope
from walmerklx_platform.common.observability import record_queue_depth_delta, trace_span
from walmerklx_platform.common.service_runtime import create_service_app

SUPPORTED_SWARMS: List[str] = [
    "trifecta_agent",
    "finance_agent",
    "medical_agent",
    "cyber_defense_agent",
    "devsecops_agent",
    "legal_agent",
    "ecommerce_agent",
    "smart_city_agent",
]

_RUNS: Dict[str, Dict[str, Any]] = {}

app = create_service_app(
    service_name="walmerklx-agent-orchestrator",
    description="Multi-agent swarm registry and tenant-scoped workflow execution dispatch",
    readiness_check=lambda: {"swarms_registered": len(SUPPORTED_SWARMS) == 8},
)


class DispatchRunRequest(BaseModel):
    tenant_id: str
    agent_id: str
    input_data: Dict[str, Any] = {}


@app.get("/v1/agents")
def list_agents(principal: AuthPrincipal = Depends(require_principal)):
    return {
        "tenant_id": principal.tenant_id,
        "count": len(SUPPORTED_SWARMS),
        "agents": [{"id": s, "status": "available"} for s in SUPPORTED_SWARMS],
    }


@app.post("/v1/runs")
def dispatch_run(
    req: DispatchRunRequest,
    principal: AuthPrincipal = Depends(require_scope("agents:run")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    if req.agent_id not in SUPPORTED_SWARMS:
        raise HTTPException(status_code=404, detail=f"Unknown agent swarm '{req.agent_id}'.")

    with trace_span(
        "walmerklx.agent.orchestration",
        attributes={"walmerklx.tenant_id": req.tenant_id, "walmerklx.agent_id": req.agent_id},
    ):
        run_id = f"run_{uuid.uuid4().hex}"
        record = {
            "run_id": run_id,
            "tenant_id": req.tenant_id,
            "agent_id": req.agent_id,
            "requested_by": principal.sub,
            "status": "QUEUED_FOR_WORKER",
        }
        _RUNS[run_id] = record
        record_queue_depth_delta(service="walmerklx-agent-orchestrator", queue="runs", delta=1)
        return record


@app.get("/v1/runs/{run_id}")
def get_run(run_id: str, principal: AuthPrincipal = Depends(require_principal)):
    record = _RUNS.get(run_id)
    if not record:
        raise HTTPException(status_code=404, detail="Run not found.")
    enforce_tenant_boundary(principal, record["tenant_id"])
    return record


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8103")))
