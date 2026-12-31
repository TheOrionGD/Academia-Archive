"""walmerklx-gateway (:8100) — Edge API Gateway & Authentication / Tenant Boundary."""

from __future__ import annotations

import os
import sys
from typing import Any, Dict

import httpx
from fastapi import Depends, HTTPException, Request, Response
from pydantic import BaseModel

_REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from walmerklx_platform.common.auth import (
    AuthPrincipal,
    require_principal,
    strip_untrusted_identity_headers,
)
from walmerklx_platform.common.registry import SERVICE_REGISTRY, get_service_url
from walmerklx_platform.common.service_runtime import create_service_app
from walmerklx_platform.common.workload_identity import WorkloadRequestContext, format_spiffe_id, get_trust_domain

# Explicit edge-route map (internal services are NEVER directly exposed to clients)
ROUTE_MAP: Dict[str, str] = {
    "identity": "walmerklx-identity",
    "policy": "walmerklx-policy",
    "orchestrator": "walmerklx-agent-orchestrator",
    "tools": "walmerklx-tool-gateway",
    "models": "walmerklx-model-gateway",
    "audit": "walmerklx-audit",
    "telemetry": "walmerklx-telemetry",
    "admin": "walmerklx-admin-api",
}

app = create_service_app(
    service_name="walmerklx-gateway",
    description="Single external API Gateway enforcing authentication, tenant boundary, and header sanitization",
    readiness_check=lambda: {"route_map_loaded": len(ROUTE_MAP) == 8, "registry_loaded": len(SERVICE_REGISTRY) == 10},
)


class GatewaySessionInfo(BaseModel):
    sub: str
    tenant_id: str
    roles: list[str]
    scopes: list[str]
    edge_boundary: str = "walmerklx-gateway"


@app.get("/v1/session", response_model=GatewaySessionInfo)
def get_verified_session(principal: AuthPrincipal = Depends(require_principal)):
    """Return the server-verified caller identity & tenant context."""
    return GatewaySessionInfo(
        sub=principal.sub,
        tenant_id=principal.tenant_id,
        roles=list(principal.roles),
        scopes=list(principal.scopes),
    )


@app.get("/v1/services")
def list_registered_services(principal: AuthPrincipal = Depends(require_principal)):
    """Expose service catalog metadata (without leaking internal credentials)."""
    return {
        "tenant_id": principal.tenant_id,
        "services": [
            {
                "name": desc.name,
                "trust_zone": desc.trust_zone,
                "description": desc.description,
            }
            for desc in SERVICE_REGISTRY.values()
        ],
    }


@app.api_route("/v1/proxy/{service_key}/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_to_service(
    service_key: str,
    path: str,
    request: Request,
    principal: AuthPrincipal = Depends(require_principal),
):
    """Sanitize untrusted client headers, inject verified identity, and forward internally."""
    service_name = ROUTE_MAP.get(service_key)
    if not service_name:
        raise HTTPException(status_code=404, detail=f"Unknown gateway route '{service_key}'.")

    upstream_url = f"{get_service_url(service_name)}/{path.lstrip('/')}"
    if request.url.query:
        upstream_url = f"{upstream_url}?{request.url.query}"

    # Strip spoofable headers BEFORE injecting verified server-side claims & 11-field context
    td = get_trust_domain()
    fwd_headers = strip_untrusted_identity_headers(dict(request.headers))
    fwd_headers.pop("host", None)
    base_ctx: WorkloadRequestContext = request.state.workload_context
    verified_ctx = WorkloadRequestContext(
        trace_id=base_ctx.trace_id,
        request_id=base_ctx.request_id,
        tenant_id=principal.tenant_id,
        source_workload_id=format_spiffe_id("service", "walmerklx-gateway", td),
        destination_workload_id=format_spiffe_id("service", service_name, td),
        agent_id=request.headers.get("x-agent-id", ""),
        user_id=principal.sub,
        capability_id="",
        policy_decision_id="",
        parent_task_id=request.headers.get("x-parent-task-id", ""),
        risk_classification="LOW",
    )
    fwd_headers.update(verified_ctx.to_headers())
    fwd_headers["X-Verified-Tenant-Id"] = principal.tenant_id
    fwd_headers["X-Verified-Subject"] = principal.sub
    fwd_headers["X-Verified-Scopes"] = ",".join(principal.scopes)

    body = await request.body()
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            upstream_resp = await client.request(
                method=request.method,
                url=upstream_url,
                headers=fwd_headers,
                content=body,
            )
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail=f"Upstream service '{service_name}' unavailable: {exc}") from exc

    return Response(
        content=upstream_resp.content,
        status_code=upstream_resp.status_code,
        media_type=upstream_resp.headers.get("content-type", "application/json"),
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8100")))
