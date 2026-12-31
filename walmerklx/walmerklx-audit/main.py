"""walmerklx-audit (:8106) — Production-Grade Append-Only Cryptographic Audit Ledger."""

from __future__ import annotations

import logging
import os
import sys
from contextlib import asynccontextmanager
from typing import Any, Dict, List, Optional

from fastapi import Depends, HTTPException, Query
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

_SERVICE_ROOT = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.normpath(os.path.join(_SERVICE_ROOT, ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)
if _SERVICE_ROOT not in sys.path:
    sys.path.insert(0, _SERVICE_ROOT)

from audit.exporters import SUPPORTED_EXPORT_FORMATS, export_events
from audit.ledger import AuditLedger
from walmerklx_platform.common.auth import AuthPrincipal, enforce_tenant_boundary, require_principal, require_scope
from walmerklx_platform.common.observability import (
    EventCategory,
    log_event,
    record_privileged_action_audited,
    trace_span,
)
from walmerklx_platform.common.service_runtime import create_service_app

_LOGGER = logging.getLogger("walmerklx-audit")
from walmerklx_platform.common.walmerklx_env import is_production

_DEFAULT_DB_PATH = os.path.join(_SERVICE_ROOT, "data", "walmerklx_audit_ledger.db")
_LEDGER_INSTANCE: Optional[AuditLedger] = None
_STARTUP_VERIFICATION: Dict[str, Any] = {"valid": True, "checked": False}


def get_ledger() -> AuditLedger:
    global _LEDGER_INSTANCE
    if _LEDGER_INSTANCE is None:
        db_path = os.getenv("WALMERKLX_AUDIT_DB_PATH", _DEFAULT_DB_PATH)
        auto_anchor = int(os.getenv("WALMERKLX_AUDIT_AUTO_ANCHOR_BATCH_SIZE", "0"))
        _LEDGER_INSTANCE = AuditLedger(db_path=db_path, auto_anchor_batch_size=auto_anchor)
    return _LEDGER_INSTANCE


def run_startup_verification() -> Dict[str, Any]:
    global _STARTUP_VERIFICATION
    verify_enabled = os.getenv("WALMERKLX_AUDIT_VERIFY_ON_STARTUP", "true").lower() not in ("0", "false", "no")
    if not verify_enabled:
        _STARTUP_VERIFICATION = {"valid": True, "checked": False, "reason": "disabled_by_env"}
        return _STARTUP_VERIFICATION
    report = get_ledger().verify_all(verify_anchors=True)
    report["checked"] = True
    _STARTUP_VERIFICATION = report
    if is_production() and not report["ledger_valid"]:
        raise RuntimeError(f"CRITICAL: Audit ledger integrity check failed on startup: {report}")
    return report


def _require_any_scope(*allowed_scopes: str):
    def _dep(principal: AuthPrincipal = Depends(require_principal)) -> AuthPrincipal:
        if any(principal.has_scope(scope) for scope in allowed_scopes):
            return principal
        raise HTTPException(
            status_code=403,
            detail=f"Forbidden: requires one of scopes {list(allowed_scopes)}.",
        )
    return _dep


def _readiness_check() -> Dict[str, bool]:
    ledger = get_ledger()
    clock = ledger.check_clock()
    return {
        "ledger_store": os.path.exists(ledger.db_path),
        "startup_verification": bool(_STARTUP_VERIFICATION.get("ledger_valid", _STARTUP_VERIFICATION.get("valid", True))),
        "clock_sync": bool(clock.healthy),
    }


app = create_service_app(
    service_name="walmerklx-audit",
    description=(
        "Production-grade append-only tenant-scoped cryptographic audit ledger with hash chaining, "
        "Merkle roots, Ed25519 signed batches, external anchoring, WORM storage, SIEM export, "
        "clock synchronization checks, retention policies, and legal holds."
    ),
    version="2.0.0",
    readiness_check=_readiness_check,
)

# Run startup verification eagerly on load so readiness reflects integrity immediately.
run_startup_verification()


@asynccontextmanager
async def _audit_lifespan(_app):
    run_startup_verification()
    yield


class AuditEventRequest(BaseModel):
    tenant_id: str
    event_type: str
    agent_id: str
    payload: Dict[str, Any] = Field(default_factory=dict)
    # 9-question structured forensic fields (all optional for backward compatibility)
    request_id: Optional[str] = None
    action: Optional[str] = None
    summary: Optional[str] = None
    resource: Optional[str] = None
    source: Optional[str] = None
    destination: Optional[str] = None
    agent_role: Optional[str] = None
    workload_id: Optional[str] = None
    initiator: Optional[Dict[str, Any]] = None
    policy_id: Optional[str] = None
    policy_version: Optional[str] = None
    policy_decision: Optional[str] = None
    policy_reason: Optional[str] = None
    tools_called: List[Dict[str, Any]] = Field(default_factory=list)
    model: Optional[Dict[str, Any]] = None
    data_exposed: Optional[Dict[str, Any]] = None
    human_approval: Optional[Dict[str, Any]] = None
    outcome: Optional[Dict[str, Any]] = None
    parent_nodes: List[str] = Field(default_factory=list)


class RetentionPolicyRequest(BaseModel):
    retention_days: int = Field(..., ge=1)
    mode: str = Field(default="COMPLIANCE")
    auto_archive_worm: bool = True


class LegalHoldRequest(BaseModel):
    reason: str
    case_ref: Optional[str] = None
    scope_type: str = Field(default="all")
    scope_value: Optional[str] = None


class LegalHoldReleaseRequest(BaseModel):
    reason: str = ""


# ---------------------------------------------------------------------------
# Append-only ingestion (writer-only scope; NO PUT/PATCH/DELETE endpoints exist)
# ---------------------------------------------------------------------------
@app.post("/v1/events")
def append_event(
    req: AuditEventRequest,
    principal: AuthPrincipal = Depends(require_scope("audit:write")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    with trace_span(
        "walmerklx.audit.write",
        attributes={
            "walmerklx.tenant_id": req.tenant_id,
            "walmerklx.agent_id": req.agent_id,
            "walmerklx.audit.event_type": req.event_type,
        },
    ):
        try:
            with trace_span(
                "walmerklx.db.operation",
                attributes={
                    "db.system": "sqlite",
                    "db.operation": "INSERT",
                    "walmerklx.tenant_id": req.tenant_id,
                },
            ):
                event = get_ledger().append_event(
                    tenant_id=req.tenant_id,
                    event_type=req.event_type,
                    agent_id=req.agent_id,
                    actor=principal.sub,
                    payload=req.payload,
                    request_id=req.request_id,
                    action=req.action,
                    summary=req.summary,
                    resource=req.resource,
                    source=req.source,
                    destination=req.destination,
                    agent_role=req.agent_role,
                    workload_id=req.workload_id,
                    initiator=req.initiator or {"user_id": principal.sub, "roles": list(principal.roles)},
                    policy_id=req.policy_id,
                    policy_version=req.policy_version,
                    policy_decision=req.policy_decision,
                    policy_reason=req.policy_reason,
                    tools_called=req.tools_called,
                    model=req.model,
                    data_exposed=req.data_exposed,
                    human_approval=req.human_approval,
                    outcome=req.outcome,
                    parent_nodes=req.parent_nodes,
                )
            record_privileged_action_audited(tenant_id=req.tenant_id, event_type=req.event_type)
            log_event(
                _LOGGER,
                category=EventCategory.AUDIT_WRITE,
                event_name="audit.event.appended",
                message=f"Audit event appended: {req.event_type}",
                tenant_id=req.tenant_id,
                agent_id=req.agent_id,
                request_id=req.request_id or "",
                attributes={"event_type": req.event_type, "event_id": event.get("event_id", "")},
            )
            return event
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc


# ---------------------------------------------------------------------------
# Read, forensic trace & integrity verification (tenant-isolated, read-only DB)
# ---------------------------------------------------------------------------
@app.get("/v1/events/{tenant_id}")
def list_tenant_events(
    tenant_id: str,
    limit: Optional[int] = Query(default=None, ge=1, le=10000),
    since_seq: int = Query(default=0, ge=0),
    request_id: Optional[str] = Query(default=None),
    principal: AuthPrincipal = Depends(_require_any_scope("audit:read", "read")),
):
    enforce_tenant_boundary(principal, tenant_id)
    events = get_ledger().list_events(tenant_id, limit=limit, since_seq=since_seq, request_id=request_id)
    return {"tenant_id": tenant_id, "count": len(events), "events": events}


@app.get("/v1/verify/{tenant_id}")
def verify_tenant_chain(
    tenant_id: str,
    verify_anchors: bool = Query(default=True),
    principal: AuthPrincipal = Depends(_require_any_scope("audit:read", "read")),
):
    enforce_tenant_boundary(principal, tenant_id)
    return get_ledger().verify_tenant(tenant_id, verify_anchors=verify_anchors)


@app.get("/v1/trace/{tenant_id}/{request_id}")
def trace_request_forensics(
    tenant_id: str,
    request_id: str,
    principal: AuthPrincipal = Depends(_require_any_scope("audit:read", "read")),
):
    enforce_tenant_boundary(principal, tenant_id)
    return get_ledger().trace_request_forensics(tenant_id, request_id)


# ---------------------------------------------------------------------------
# Signed Merkle batches, external anchoring & inclusion proofs
# ---------------------------------------------------------------------------
@app.post("/v1/batches/{tenant_id}/seal")
def seal_batch(
    tenant_id: str,
    principal: AuthPrincipal = Depends(_require_any_scope("audit:seal", "audit:anchor")),
):
    enforce_tenant_boundary(principal, tenant_id)
    try:
        return get_ledger().seal_and_anchor_batch(tenant_id=tenant_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/v1/batches/{tenant_id}")
def list_batches(
    tenant_id: str,
    principal: AuthPrincipal = Depends(_require_any_scope("audit:read", "read")),
):
    enforce_tenant_boundary(principal, tenant_id)
    batches = get_ledger().list_batches(tenant_id)
    return {"tenant_id": tenant_id, "count": len(batches), "batches": batches}


@app.get("/v1/anchors/{tenant_id}")
def list_anchors(
    tenant_id: str,
    principal: AuthPrincipal = Depends(_require_any_scope("audit:read", "read")),
):
    enforce_tenant_boundary(principal, tenant_id)
    anchors = get_ledger().list_anchors(tenant_id)
    return {"tenant_id": tenant_id, "count": len(anchors), "anchors": anchors}


@app.get("/v1/proofs/{tenant_id}/{event_id}")
def get_merkle_proof(
    tenant_id: str,
    event_id: str,
    principal: AuthPrincipal = Depends(_require_any_scope("audit:read", "read")),
):
    enforce_tenant_boundary(principal, tenant_id)
    try:
        return get_ledger().get_merkle_proof_for_event(tenant_id, event_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


# ---------------------------------------------------------------------------
# SIEM & JSONL export
# ---------------------------------------------------------------------------
@app.get("/v1/export/{tenant_id}")
def export_tenant_audit(
    tenant_id: str,
    format: str = Query(default="jsonl", description=f"Export format: {', '.join(SUPPORTED_EXPORT_FORMATS)}"),
    since_seq: int = Query(default=0, ge=0),
    principal: AuthPrincipal = Depends(require_scope("audit:export")),
):
    enforce_tenant_boundary(principal, tenant_id)
    events = get_ledger().list_events(tenant_id, since_seq=since_seq)
    try:
        media_type, body = export_events(events, format)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return PlainTextResponse(content=body, media_type=media_type)


# ---------------------------------------------------------------------------
# Clock synchronization status
# ---------------------------------------------------------------------------
@app.get("/v1/clock/status")
def clock_status(
    principal: AuthPrincipal = Depends(require_principal),
):
    return get_ledger().check_clock().to_dict()


# ---------------------------------------------------------------------------
# Retention policies & legal holds
# ---------------------------------------------------------------------------
@app.get("/v1/retention/{tenant_id}")
def get_retention_policy(
    tenant_id: str,
    principal: AuthPrincipal = Depends(_require_any_scope("audit:read", "audit:retention")),
):
    enforce_tenant_boundary(principal, tenant_id)
    return get_ledger().get_retention_policy(tenant_id)


@app.post("/v1/retention/{tenant_id}")
def set_retention_policy(
    tenant_id: str,
    req: RetentionPolicyRequest,
    principal: AuthPrincipal = Depends(require_scope("audit:retention")),
):
    enforce_tenant_boundary(principal, tenant_id)
    try:
        return get_ledger().set_retention_policy(
            tenant_id=tenant_id,
            retention_days=req.retention_days,
            mode=req.mode,
            auto_archive_worm=req.auto_archive_worm,
            updated_by=principal.sub,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/v1/retention/{tenant_id}/evaluate")
def evaluate_retention(
    tenant_id: str,
    principal: AuthPrincipal = Depends(_require_any_scope("audit:read", "audit:retention")),
):
    enforce_tenant_boundary(principal, tenant_id)
    return get_ledger().evaluate_retention(tenant_id)


@app.get("/v1/legal-holds/{tenant_id}")
def list_legal_holds(
    tenant_id: str,
    active_only: bool = Query(default=False),
    principal: AuthPrincipal = Depends(_require_any_scope("audit:read", "audit:retention")),
):
    enforce_tenant_boundary(principal, tenant_id)
    holds = get_ledger().list_legal_holds(tenant_id, active_only=active_only)
    return {"tenant_id": tenant_id, "count": len(holds), "legal_holds": holds}


@app.post("/v1/legal-holds/{tenant_id}")
def create_legal_hold(
    tenant_id: str,
    req: LegalHoldRequest,
    principal: AuthPrincipal = Depends(require_scope("audit:retention")),
):
    enforce_tenant_boundary(principal, tenant_id)
    try:
        return get_ledger().create_legal_hold(
            tenant_id=tenant_id,
            reason=req.reason,
            created_by=principal.sub,
            case_ref=req.case_ref,
            scope_type=req.scope_type,
            scope_value=req.scope_value,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/v1/legal-holds/{tenant_id}/{hold_id}/release")
def release_legal_hold(
    tenant_id: str,
    hold_id: str,
    req: LegalHoldReleaseRequest,
    principal: AuthPrincipal = Depends(require_scope("audit:retention")),
):
    enforce_tenant_boundary(principal, tenant_id)
    try:
        return get_ledger().release_legal_hold(
            tenant_id=tenant_id,
            hold_id=hold_id,
            actor=principal.sub,
            reason=req.reason,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8106")))
