"""Server-side authentication, tenant isolation, and RBAC enforcement.

Security rules:
- The Electron/Web client is NEVER trusted as a security boundary.
- All identity, tenant, role, and scope headers from clients are stripped at the gateway.
- Tokens are verified cryptographically server-side (HMAC-SHA256 compact token format).
- Production fails closed if WALMERKLX_AUTH_SECRET is missing or weak (<32 bytes).
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import sys
import time
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Set

from fastapi import Depends, HTTPException, Request

_REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from walmerklx_platform.common.walmerklx_env import is_production

# Untrusted headers that clients MUST NOT be allowed to spoof
UNTRUSTED_IDENTITY_HEADERS: Set[str] = {
    "x-tenant-id",
    "x-user-id",
    "x-user-role",
    "x-user-roles",
    "x-user-scopes",
    "x-admin",
    "x-is-admin",
    "x-walmerklx-verified",
    "x-walmerklx-enforced",
    "x-source-workload-id",
    "x-destination-workload-id",
    "x-policy-decision-id",
    "x-capability-id",
    "x-risk-classification",
    "x-spiffe-jwt-svid",
}

_DEV_FALLBACK_SECRET = "walmerklx-dev-only-insecure-secret-do-not-use-in-prod"


@dataclass(frozen=True)
class AuthPrincipal:
    """Server-verified caller identity and tenant boundary."""

    sub: str
    tenant_id: str
    roles: tuple[str, ...]
    scopes: tuple[str, ...]
    exp: int

    def has_scope(self, scope: str) -> bool:
        return scope in self.scopes or "admin:*" in self.scopes

    def can_access_tenant(self, tenant_id: str) -> bool:
        if self.tenant_id == tenant_id:
            return True
        return "platform:all_tenants" in self.scopes


def _get_auth_secret() -> bytes:
    secret = os.getenv("WALMERKLX_AUTH_SECRET", "").strip()
    if is_production():
        if len(secret) < 32:
            raise RuntimeError(
                "CRITICAL SECURITY ENFORCEMENT: WALMERKLX_AUTH_SECRET must be set to at least 32 characters in production."
            )
        return secret.encode("utf-8")
    return (secret or _DEV_FALLBACK_SECRET).encode("utf-8")


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(text: str) -> bytes:
    padding = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + padding)


def create_signed_token(
    *,
    sub: str,
    tenant_id: str,
    roles: Iterable[str] = ("operator",),
    scopes: Iterable[str] = ("read",),
    ttl_seconds: int = 3600,
    secret: Optional[bytes] = None,
) -> str:
    """Issue a compact HMAC-SHA256 signed bearer token (v1.<payload>.<sig>)."""
    key = secret if secret is not None else _get_auth_secret()
    payload = {
        "sub": sub,
        "tenant_id": tenant_id,
        "roles": list(roles),
        "scopes": list(scopes),
        "iat": int(time.time()),
        "exp": int(time.time()) + int(ttl_seconds),
    }
    encoded_payload = _b64url_encode(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    signing_input = f"v1.{encoded_payload}".encode("ascii")
    sig = _b64url_encode(hmac.new(key, signing_input, hashlib.sha256).digest())
    return f"v1.{encoded_payload}.{sig}"


def verify_signed_token(token: str, *, secret: Optional[bytes] = None) -> AuthPrincipal:
    """Cryptographically verify a signed bearer token. Raises HTTP 401 on any failure."""
    if not token or not isinstance(token, str):
        raise HTTPException(status_code=401, detail="Missing authentication token.")
    parts = token.strip().split(".")
    if len(parts) != 3 or parts[0] != "v1":
        raise HTTPException(status_code=401, detail="Malformed authentication token.")

    _, encoded_payload, provided_sig = parts
    key = secret if secret is not None else _get_auth_secret()
    signing_input = f"v1.{encoded_payload}".encode("ascii")
    expected_sig = _b64url_encode(hmac.new(key, signing_input, hashlib.sha256).digest())

    if not hmac.compare_digest(provided_sig, expected_sig):
        raise HTTPException(status_code=401, detail="Invalid token signature.")

    try:
        payload = json.loads(_b64url_decode(encoded_payload).decode("utf-8"))
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid token payload.") from exc

    exp = int(payload.get("exp", 0))
    if exp <= int(time.time()):
        raise HTTPException(status_code=401, detail="Authentication token expired.")

    sub = str(payload.get("sub", "")).strip()
    tenant_id = str(payload.get("tenant_id", "")).strip()
    if not sub or not tenant_id:
        raise HTTPException(status_code=401, detail="Token missing required subject or tenant_id claim.")

    return AuthPrincipal(
        sub=sub,
        tenant_id=tenant_id,
        roles=tuple(str(r) for r in payload.get("roles", [])),
        scopes=tuple(str(s) for s in payload.get("scopes", [])),
        exp=exp,
    )


def strip_untrusted_identity_headers(headers: Dict[str, str]) -> Dict[str, str]:
    """Return a copy of headers with all client-spoofable identity headers removed."""
    return {k: v for k, v in headers.items() if k.lower() not in UNTRUSTED_IDENTITY_HEADERS}


def extract_bearer_token(request: Request) -> str:
    auth_header = request.headers.get("authorization", "")
    if not auth_header.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Authorization Bearer token required.")
    token = auth_header[7:].strip()
    if not token:
        raise HTTPException(status_code=401, detail="Empty Bearer token.")
    return token


def require_principal(request: Request) -> AuthPrincipal:
    """FastAPI dependency: enforce server-side authentication on every protected route."""
    token = extract_bearer_token(request)
    principal = verify_signed_token(token)
    request.state.principal = principal
    return principal


def require_scope(required_scope: str):
    """FastAPI dependency factory: enforce server-side RBAC scope."""
    def _dep(principal: AuthPrincipal = Depends(require_principal)) -> AuthPrincipal:
        if not principal.has_scope(required_scope):
            raise HTTPException(
                status_code=403,
                detail=f"Forbidden: missing required scope '{required_scope}'.",
            )
        return principal
    return _dep


def enforce_tenant_boundary(principal: AuthPrincipal, target_tenant_id: str) -> None:
    """Enforce strict tenant isolation. Raises HTTP 403 on cross-tenant access."""
    if not target_tenant_id or not principal.can_access_tenant(target_tenant_id):
        raise HTTPException(
            status_code=403,
            detail=f"Forbidden: tenant boundary violation for tenant '{target_tenant_id}'.",
        )
