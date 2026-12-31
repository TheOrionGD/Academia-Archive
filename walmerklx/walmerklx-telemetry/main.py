"""walmerklx-telemetry (:8107) — Telemetry Ingestion wired to real BayesianTrustEngine & swarm baselines."""

from __future__ import annotations

import os
import sys
import time
from typing import Any, Dict, List

from fastapi import Depends
from pydantic import BaseModel

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.normpath(os.path.join(_HERE, ".."))
for _p in (_REPO_ROOT, _HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from baselines.swarm_baselines import get_all_agent_baselines
from siem.trust import BayesianTrustEngine
from walmerklx_platform.common.auth import AuthPrincipal, enforce_tenant_boundary, require_principal, require_scope
from walmerklx_platform.common.observability import get_observability_snapshot
from walmerklx_platform.common.service_runtime import create_service_app
from walmerklx_platform.common.slo import evaluate_slos, load_slos

_BASELINES = get_all_agent_baselines()
_EVENTS: Dict[str, List[Dict[str, Any]]] = {}
_TENANT_TRUST: Dict[str, BayesianTrustEngine] = {}


def _get_trust_engine(tenant_id: str) -> BayesianTrustEngine:
    if tenant_id not in _TENANT_TRUST:
        _TENANT_TRUST[tenant_id] = BayesianTrustEngine()
    return _TENANT_TRUST[tenant_id]


app = create_service_app(
    service_name="walmerklx-telemetry",
    description="Centralized telemetry ingestion wired to BayesianTrustEngine and swarm semantic baselines",
    readiness_check=lambda: {
        "telemetry_ingest": True,
        "baselines_loaded": len(_BASELINES) > 0,
    },
)


class TelemetrySignal(BaseModel):
    tenant_id: str
    service: str
    metric_name: str
    value: float
    tags: Dict[str, str] = {}


@app.post("/v1/telemetry")
def ingest_telemetry(
    signal: TelemetrySignal,
    principal: AuthPrincipal = Depends(require_scope("telemetry:write")),
):
    enforce_tenant_boundary(principal, signal.tenant_id)
    bucket = _EVENTS.setdefault(signal.tenant_id, [])
    record = {**signal.model_dump(), "timestamp": time.time(), "ingested_by": principal.sub}
    bucket.append(record)
    return {"accepted": True, "tenant_id": signal.tenant_id, "count": len(bucket)}


@app.get("/v1/telemetry/{tenant_id}")
def query_telemetry(
    tenant_id: str,
    principal: AuthPrincipal = Depends(require_principal),
):
    enforce_tenant_boundary(principal, tenant_id)
    items = _EVENTS.get(tenant_id, [])
    return {"tenant_id": tenant_id, "count": len(items), "signals": items[-100:]}


@app.get("/v1/baselines")
def list_baselines(principal: AuthPrincipal = Depends(require_principal)):
    return {
        "tenant_id": principal.tenant_id,
        "count": len(_BASELINES),
        "agents": sorted(_BASELINES.keys()),
    }


@app.get("/v1/trust/{tenant_id}/{agent_id}")
def get_agent_trust(
    tenant_id: str,
    agent_id: str,
    principal: AuthPrincipal = Depends(require_principal),
):
    enforce_tenant_boundary(principal, tenant_id)
    engine = _get_trust_engine(tenant_id)
    return {"tenant_id": tenant_id, "agent_id": agent_id, "trust": engine.get_trust_metrics(agent_id)}


@app.get("/v1/observability/summary")
def observability_summary(principal: AuthPrincipal = Depends(require_principal)):
    """Return OpenTelemetry signal catalog, standard metadata, and active series counts."""
    return get_observability_snapshot()


@app.get("/v1/slos")
def list_slos(principal: AuthPrincipal = Depends(require_principal)):
    """Return machine-readable Service-Level Objective (SLO) targets."""
    defs = load_slos()
    return {
        "count": len(defs),
        "slos": [d.__dict__ for d in defs],
    }


@app.post("/v1/slos/evaluate")
def evaluate_slo_report(
    observed: Dict[str, float],
    principal: AuthPrincipal = Depends(require_principal),
):
    """Evaluate observed telemetry measurements against defined SLO targets."""
    return evaluate_slos(observed)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8107")))
