"""walmerklx-identity (:8101) — Identity, Tenant Token Verification, Capabilities & Revocation."""

from __future__ import annotations

import os
import sys
import time
import uuid
from typing import Dict, List, Set

from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field

_REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from walmerklx_platform.common.auth import (
    AuthPrincipal,
    enforce_tenant_boundary,
    require_principal,
    require_scope,
    verify_signed_token,
)
from walmerklx_platform.common.service_runtime import create_service_app
from walmerklx_platform.common.workload_identity import (
    DEFAULT_SVID_TTL_SECONDS,
    JwtSvidManager,
    RevocationRegistry,
    WorkloadIdentityError,
    get_trust_domain,
)

# In-memory baseline capability & revocation store (backed by persistent DB in deployed cluster)
_CAPABILITIES: Dict[str, Dict] = {}
_REVOKED_IDS: Set[str] = set()
_REVOCATION = RevocationRegistry()
_SVID_MANAGER = JwtSvidManager(revocation=_REVOCATION)

app = create_service_app(
    service_name="walmerklx-identity",
    description="Agent & operator identity service (SPIFFE/SPIRE X.509/JWT-SVIDs, KMS signing, revocation)",
    require_spiffe=True,
    readiness_check=lambda: {
        "identity_store": True,
        "revocation_list": True,
        "trust_domain_configured": bool(get_trust_domain()),
        "svid_signer_ready": _SVID_MANAGER.signer is not None,
    },
)


class TokenVerifyRequest(BaseModel):
    token: str


class CapabilityIssueRequest(BaseModel):
    tenant_id: str
    subject_did: str
    resource: str
    action: str
    ttl_seconds: int = Field(default=300, ge=1, le=86400)


class CapabilityRevokeRequest(BaseModel):
    tenant_id: str
    capability_id: str
    reason: str = "manual_revocation"


@app.post("/v1/tokens/verify")
def verify_token_endpoint(req: TokenVerifyRequest):
    """Server-side cryptographic token verification endpoint for internal mesh peers."""
    principal = verify_signed_token(req.token)
    return {
        "valid": True,
        "sub": principal.sub,
        "tenant_id": principal.tenant_id,
        "roles": list(principal.roles),
        "scopes": list(principal.scopes),
        "exp": principal.exp,
    }


@app.post("/v1/capabilities/issue")
def issue_capability(
    req: CapabilityIssueRequest,
    principal: AuthPrincipal = Depends(require_scope("identity:write")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    now = int(time.time())
    cap_id = f"cap_{uuid.uuid4().hex}"
    record = {
        "capability_id": cap_id,
        "tenant_id": req.tenant_id,
        "subject_did": req.subject_did,
        "resource": req.resource,
        "action": req.action,
        "issued_by": principal.sub,
        "issued_at": now,
        "expires_at": now + req.ttl_seconds,
        "revoked": False,
    }
    _CAPABILITIES[cap_id] = record
    return record


@app.get("/v1/capabilities/{capability_id}")
def get_capability(
    capability_id: str,
    principal: AuthPrincipal = Depends(require_principal),
):
    record = _CAPABILITIES.get(capability_id)
    if not record:
        raise HTTPException(status_code=404, detail="Capability not found.")
    enforce_tenant_boundary(principal, record["tenant_id"])
    return {**record, "revoked": capability_id in _REVOKED_IDS}


@app.post("/v1/capabilities/revoke")
def revoke_capability(
    req: CapabilityRevokeRequest,
    principal: AuthPrincipal = Depends(require_scope("identity:write")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    record = _CAPABILITIES.get(req.capability_id)
    if record:
        enforce_tenant_boundary(principal, record["tenant_id"])
        record["revoked"] = True
    _REVOKED_IDS.add(req.capability_id)
    return {
        "capability_id": req.capability_id,
        "tenant_id": req.tenant_id,
        "revoked": True,
        "reason": req.reason,
    }


@app.get("/v1/revocations")
def list_revocations(principal: AuthPrincipal = Depends(require_scope("identity:read"))):
    return {
        "count": len(_REVOKED_IDS),
        "revoked_ids": sorted(_REVOKED_IDS),
        "svid_revocations": _REVOCATION.snapshot(),
    }


class JwtSvidIssueRequest(BaseModel):
    tenant_id: str
    spiffe_id: str
    audience: str
    ttl_seconds: int = Field(default=DEFAULT_SVID_TTL_SECONDS, ge=1, le=3600)


class JwtSvidVerifyRequest(BaseModel):
    token: str
    expected_audience: str | None = None


class SvidRevokeRequest(BaseModel):
    tenant_id: str
    jti: str | None = None
    spiffe_id: str | None = None


@app.get("/v1/trust-domain")
def get_active_trust_domain(principal: AuthPrincipal = Depends(require_principal)):
    """Return active SPIFFE trust domain and signer metadata (never exposes key material)."""
    return {
        "trust_domain": _SVID_MANAGER.trust_domain,
        "signer_provider": _SVID_MANAGER.signer.provider,
        "signer_key_id": _SVID_MANAGER.signer.key_id,
    }


@app.post("/v1/svid/jwt/issue")
def issue_jwt_svid(
    req: JwtSvidIssueRequest,
    principal: AuthPrincipal = Depends(require_scope("identity:write")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    try:
        issued = _SVID_MANAGER.issue_jwt_svid(
            spiffe_id=req.spiffe_id,
            audience=req.audience,
            tenant_id=req.tenant_id,
            ttl_seconds=req.ttl_seconds,
        )
    except WorkloadIdentityError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "token": issued.token,
        "spiffe_id": issued.spiffe_id,
        "audience": issued.audience,
        "trust_domain": issued.trust_domain,
        "jti": issued.jti,
        "iat": issued.iat,
        "exp": issued.exp,
        "key_id": issued.key_id,
        "provider": issued.provider,
    }


@app.post("/v1/svid/jwt/verify")
def verify_jwt_svid(req: JwtSvidVerifyRequest):
    try:
        claims = _SVID_MANAGER.verify_jwt_svid(req.token, expected_audience=req.expected_audience)
    except WorkloadIdentityError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc
    return {"valid": True, "claims": claims}


@app.post("/v1/svid/revoke")
def revoke_svid(
    req: SvidRevokeRequest,
    principal: AuthPrincipal = Depends(require_scope("identity:write")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    if req.jti:
        _REVOCATION.revoke_jti(req.jti)
    if req.spiffe_id:
        _REVOCATION.revoke_workload(req.spiffe_id)
    return {"revoked": True, "jti": req.jti, "spiffe_id": req.spiffe_id}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8101")))
