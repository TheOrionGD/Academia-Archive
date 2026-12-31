"""SPIFFE/SPIRE Workload Identity, JWT-SVID, KMS/HSM Signer & Request Context.

Implements:
- Separate SPIFFE trust domains per environment (dev / staging / prod).
- Short-lived JWT-SVID issuance & verification (signature, trust domain, aud, exp, revocation).
- Automatic SVID rotation with update callbacks (no process restart).
- Cloud KMS / HSM signing abstraction (no long-lived private keys in app containers).
- Canonical 11-field WorkloadRequestContext propagated on every request.
"""

from __future__ import annotations

import abc
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Callable, Dict, Iterable, List, Optional, Set, Tuple

from walmerklx_platform.common.walmerklx_env import get_env_name, is_production

# Separate trust domains per environment (NEVER shared across environments)
ENVIRONMENT_TRUST_DOMAINS: Dict[str, str] = {
    "development": "dev.walmerklx.internal",
    "staging": "staging.walmerklx.internal",
    "production": "prod.walmerklx.internal",
}

VALID_KMS_PROVIDERS: Set[str] = {"aws-kms", "gcp-kms", "azure-keyvault", "pkcs11-hsm"}
VALID_RISK_LEVELS: Set[str] = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
_SPIFFE_ID_RE = re.compile(r"^spiffe://([a-z0-9.-]+)/([a-zA-Z0-9._/-]+)$")

# Max allowed JWT-SVID TTL in production (short-lived: 15 minutes)
MAX_PROD_SVID_TTL_SECONDS = 900
DEFAULT_SVID_TTL_SECONDS = 300


class WorkloadIdentityError(RuntimeError):
    """Raised when workload identity, trust domain, KMS, or revocation checks fail."""


def get_trust_domain() -> str:
    """Resolve active SPIFFE trust domain for this environment."""
    env = get_env_name()
    configured = os.getenv("SPIFFE_TRUST_DOMAIN", "").strip()
    expected = ENVIRONMENT_TRUST_DOMAINS[env]
    if configured:
        if is_production() and configured != expected:
            # Allow explicit prod override only if it doesn't reuse dev/staging trust domains
            if configured in (ENVIRONMENT_TRUST_DOMAINS["development"], ENVIRONMENT_TRUST_DOMAINS["staging"]):
                raise WorkloadIdentityError(
                    f"CRITICAL SECURITY ENFORCEMENT: Production cannot use non-production trust domain '{configured}'."
                )
        return configured
    return expected


def format_spiffe_id(kind: str, name: str, trust_domain: Optional[str] = None) -> str:
    """Build a canonical SPIFFE ID: spiffe://<trust-domain>/<service|agent>/<name>."""
    if kind not in ("service", "agent", "workload"):
        raise WorkloadIdentityError(f"Unsupported SPIFFE workload kind: '{kind}'.")
    safe_name = name.strip().strip("/")
    if not safe_name:
        raise WorkloadIdentityError("SPIFFE workload name cannot be empty.")
    td = trust_domain or get_trust_domain()
    return f"spiffe://{td}/{kind}/{safe_name}"


def parse_and_validate_spiffe_id(spiffe_id: str, expected_trust_domain: Optional[str] = None) -> Tuple[str, str]:
    """Validate SPIFFE ID syntax and enforce trust domain constraint."""
    match = _SPIFFE_ID_RE.match(spiffe_id or "")
    if not match:
        raise WorkloadIdentityError(f"Invalid SPIFFE ID format: '{spiffe_id}'.")
    td, path = match.group(1), match.group(2)
    target_td = expected_trust_domain or get_trust_domain()
    if td != target_td:
        raise WorkloadIdentityError(
            f"Trust domain mismatch: got '{td}', expected '{target_td}'."
        )
    return td, path


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + ("=" * (-len(text) % 4)))


# ------------------------------------------------------------------------------
# Cloud KMS / HSM Signer Abstraction (No long-lived private keys in containers)
# ------------------------------------------------------------------------------
class KeySigner(abc.ABC):
    """Abstract signing interface backed by Cloud KMS / HSM in production."""

    @property
    @abc.abstractmethod
    def key_id(self) -> str: ...

    @property
    @abc.abstractmethod
    def provider(self) -> str: ...

    @abc.abstractmethod
    def sign(self, data: bytes) -> bytes: ...

    @abc.abstractmethod
    def verify(self, data: bytes, signature: bytes) -> bool: ...


class CloudKmsSigner(KeySigner):
    """KMS/HSM-backed signer contract (never exposes private key material)."""

    def __init__(self, *, provider: str, key_id: str, backend_sign_fn=None, backend_verify_fn=None):
        if provider not in VALID_KMS_PROVIDERS:
            raise WorkloadIdentityError(
                f"Unsupported KMS/HSM provider '{provider}'. Must be one of {sorted(VALID_KMS_PROVIDERS)}."
            )
        if not key_id or len(key_id.strip()) < 4:
            raise WorkloadIdentityError("WALMERKLX_KMS_KEY_ID must be a valid KMS/HSM key identifier.")
        self._provider = provider
        self._key_id = key_id.strip()
        self._backend_sign_fn = backend_sign_fn
        self._backend_verify_fn = backend_verify_fn

    @property
    def key_id(self) -> str:
        return self._key_id

    @property
    def provider(self) -> str:
        return self._provider

    def sign(self, data: bytes) -> bytes:
        if self._backend_sign_fn is not None:
            return self._backend_sign_fn(self._key_id, data)
        raise WorkloadIdentityError(
            f"KMS/HSM signing backend '{self._provider}' is configured for key '{self._key_id}' "
            "but no live SDK transport hook is bound."
        )

    def verify(self, data: bytes, signature: bytes) -> bool:
        if self._backend_verify_fn is not None:
            return bool(self._backend_verify_fn(self._key_id, data, signature))
        raise WorkloadIdentityError(
            f"KMS/HSM verify backend '{self._provider}' is configured for key '{self._key_id}' "
            "but no live SDK transport hook is bound."
        )


class EphemeralDevSigner(KeySigner):
    """Development/test-only ephemeral in-memory signer. FORBIDDEN in production."""

    def __init__(self, key_id: str = "dev-ephemeral-hmac-1", secret: Optional[bytes] = None):
        if is_production():
            raise WorkloadIdentityError(
                "CRITICAL SECURITY ENFORCEMENT: EphemeralDevSigner is strictly forbidden in production. "
                "Configure a Cloud KMS or HSM-backed signer (WALMERKLX_KMS_PROVIDER / WALMERKLX_KMS_KEY_ID)."
            )
        self._key_id = key_id
        self._secret = secret if secret is not None else secrets.token_bytes(32)

    @property
    def key_id(self) -> str:
        return self._key_id

    @property
    def provider(self) -> str:
        return "dev-ephemeral"

    def sign(self, data: bytes) -> bytes:
        return hmac.new(self._secret, data, hashlib.sha256).digest()

    def verify(self, data: bytes, signature: bytes) -> bool:
        expected = self.sign(data)
        return hmac.compare_digest(expected, signature)


_LOCAL_VAULT_HOSTS = frozenset({"localhost", "127.0.0.1", "::1", "vault", "walmerklx-vault"})


class VaultTransitSigner(KeySigner):
    """Local development / private-staging signer backed by HashiCorp Vault OSS Transit.

    SECURITY BOUNDARY:
      - STRICTLY FORBIDDEN in production (must use Cloud KMS / HSM).
      - Requires VAULT_TOKEN authentication; fails closed if unavailable or unauthorized.
      - Restricts VAULT_ADDR to internal/local hosts.
      - Never logs VAULT_TOKEN or raw secret material.
    """

    def __init__(
        self,
        key_id: str,
        *,
        vault_addr: Optional[str] = None,
        vault_token: Optional[str] = None,
        transit_mount: str = "transit",
        timeout_s: float = 5.0,
        audit_log: Optional[List[Dict[str, str]]] = None,
    ):
        import base64
        import http.client
        import json
        from urllib.parse import urlparse

        if is_production():
            raise WorkloadIdentityError(
                "CRITICAL SECURITY ENFORCEMENT: Local Vault Transit provider ('vault') is forbidden "
                "in production. Configure a production Cloud KMS or HSM-backed signer."
            )
        clean_key = (key_id or "").strip()
        if not clean_key or "/" in clean_key or ".." in clean_key:
            raise WorkloadIdentityError(f"Invalid Vault Transit key_id: '{key_id}'")

        addr = (vault_addr or os.getenv("VAULT_ADDR", "http://vault:8200")).strip().rstrip("/")
        parsed = urlparse(addr)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise WorkloadIdentityError(f"Invalid VAULT_ADDR scheme: '{parsed.scheme}'")
        host = (parsed.hostname or "").lower()
        if host not in _LOCAL_VAULT_HOSTS and not host.endswith(".internal") and not host.endswith(".svc.cluster.local"):
            raise WorkloadIdentityError(
                f"VaultTransitSigner only permits internal/local Vault addresses; got '{host}'."
            )

        token = (vault_token if vault_token is not None else os.getenv("VAULT_TOKEN", "")).strip()
        if not token:
            raise WorkloadIdentityError(
                "CRITICAL SECURITY ENFORCEMENT: VAULT_TOKEN is required for VaultTransitSigner (unauthenticated Vault rejected)."
            )

        self._key_id = clean_key
        self._vault_addr = addr
        self._parsed = parsed
        self._vault_token = token
        self._transit_mount = transit_mount.strip("/") or "transit"
        self._timeout_s = timeout_s
        self._audit_log: List[Dict[str, str]] = audit_log if audit_log is not None else []
        self._base64 = base64
        self._http_client = http.client
        self._json = json

    @property
    def key_id(self) -> str:
        return self._key_id

    @property
    def provider(self) -> str:
        return "vault"

    @property
    def audit_records(self) -> List[Dict[str, str]]:
        return list(self._audit_log)

    def _request(self, method: str, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        conn_cls = self._http_client.HTTPSConnection if self._parsed.scheme == "https" else self._http_client.HTTPConnection
        conn = conn_cls(self._parsed.netloc, timeout=self._timeout_s)
        body = self._json.dumps(payload).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "X-Vault-Token": self._vault_token,
        }
        try:
            conn.request(method, path, body=body, headers=headers)
            resp = conn.getresponse()
            raw = resp.read().decode("utf-8", errors="replace")
            if resp.status >= 400:
                raise WorkloadIdentityError(
                    f"Vault Transit request failed (HTTP {resp.status}) for key '{self._key_id}'."
                )
            return self._json.loads(raw) if raw else {}
        except WorkloadIdentityError:
            raise
        except Exception as exc:
            raise WorkloadIdentityError(f"Vault Transit unavailable for key '{self._key_id}': {type(exc).__name__}") from exc
        finally:
            conn.close()

    def _record_audit(self, operation: str, outcome: str) -> None:
        self._audit_log.append(
            {
                "operation": operation,
                "provider": self.provider,
                "key_id": self._key_id,
                "outcome": outcome,
            }
        )

    def sign(self, data: bytes) -> bytes:
        b64_input = self._base64.b64encode(data).decode("ascii")
        try:
            res = self._request("POST", f"/v1/{self._transit_mount}/sign/{self._key_id}", {"input": b64_input})
            sig_str = res.get("data", {}).get("signature", "")
            if not sig_str:
                raise WorkloadIdentityError(f"Vault Transit returned empty signature for key '{self._key_id}'.")
            self._record_audit("sign", "ALLOW")
            return sig_str.encode("utf-8")
        except Exception:
            self._record_audit("sign", "DENY")
            raise

    def verify(self, data: bytes, signature: bytes) -> bool:
        b64_input = self._base64.b64encode(data).decode("ascii")
        sig_str = signature.decode("utf-8")
        try:
            res = self._request(
                "POST",
                f"/v1/{self._transit_mount}/verify/{self._key_id}",
                {"input": b64_input, "signature": sig_str},
            )
            valid = bool(res.get("data", {}).get("valid", False))
            self._record_audit("verify", "ALLOW" if valid else "DENY")
            return valid
        except Exception:
            self._record_audit("verify", "DENY")
            raise


def get_active_signer() -> KeySigner:
    """Resolve the active signer (fails closed in production if KMS/HSM is unconfigured)."""
    provider = os.getenv("WALMERKLX_KMS_PROVIDER", "").strip().lower()
    key_id = os.getenv("WALMERKLX_KMS_KEY_ID", "").strip()
    if provider == "vault":
        return VaultTransitSigner(key_id=key_id or "walmerklx-staging-signing")
    if provider or key_id:
        return CloudKmsSigner(provider=provider, key_id=key_id)
    if is_production():
        raise WorkloadIdentityError(
            "CRITICAL SECURITY ENFORCEMENT: Production requires a Cloud KMS or HSM-backed signer. "
            "Set WALMERKLX_KMS_PROVIDER and WALMERKLX_KMS_KEY_ID."
        )
    shared = os.getenv("WALMERKLX_AUTH_SECRET", "").strip()
    return EphemeralDevSigner(secret=shared.encode("utf-8") if shared else None)


def assert_no_container_private_keys(scan_dirs: Iterable[str]) -> List[str]:
    """Check for forbidden long-lived private key files inside container paths."""
    found: List[str] = []
    for base in scan_dirs:
        if not base or not os.path.isdir(base):
            continue
        for root, _, files in os.walk(base):
            for name in files:
                lower = name.lower()
                if lower.endswith((".key", "_key.pem", "-key.pem", "private.pem", ".p12", ".pfx")):
                    found.append(os.path.join(root, name))
    if found and is_production():
        raise WorkloadIdentityError(
            f"CRITICAL SECURITY ENFORCEMENT: Forbidden long-lived private key files found in container: {found}"
        )
    return found


# ------------------------------------------------------------------------------
# Revocation Registry (checked on every sensitive operation)
# ------------------------------------------------------------------------------
class RevocationRegistry:
    """Thread-safe revocation list for SVID JTIs and workload SPIFFE IDs."""

    def __init__(self):
        self._lock = threading.RLock()
        self._revoked_jtis: Set[str] = set()
        self._revoked_spiffe_ids: Set[str] = set()

    def revoke_jti(self, jti: str) -> None:
        with self._lock:
            self._revoked_jtis.add(jti)

    def revoke_workload(self, spiffe_id: str) -> None:
        with self._lock:
            self._revoked_spiffe_ids.add(spiffe_id)

    def is_revoked(self, *, jti: Optional[str] = None, spiffe_id: Optional[str] = None) -> bool:
        with self._lock:
            if jti and jti in self._revoked_jtis:
                return True
            if spiffe_id and spiffe_id in self._revoked_spiffe_ids:
                return True
            return False

    def snapshot(self) -> Dict[str, List[str]]:
        with self._lock:
            return {
                "revoked_jtis": sorted(self._revoked_jtis),
                "revoked_spiffe_ids": sorted(self._revoked_spiffe_ids),
            }


# ------------------------------------------------------------------------------
# Short-Lived JWT-SVID Manager & Automatic Rotation
# ------------------------------------------------------------------------------
@dataclass
class IssuedJwtSvid:
    token: str
    spiffe_id: str
    audience: str
    trust_domain: str
    jti: str
    iat: int
    exp: int
    key_id: str
    provider: str


class JwtSvidManager:
    """Issues and verifies short-lived JWT-SVIDs with trust-domain, audience, expiry & revocation checks."""

    def __init__(
        self,
        signer: Optional[KeySigner] = None,
        revocation: Optional[RevocationRegistry] = None,
        trust_domain: Optional[str] = None,
    ):
        self.signer = signer or get_active_signer()
        self.revocation = revocation or RevocationRegistry()
        self.trust_domain = trust_domain or get_trust_domain()

    def issue_jwt_svid(
        self,
        *,
        spiffe_id: str,
        audience: str,
        tenant_id: str,
        ttl_seconds: int = DEFAULT_SVID_TTL_SECONDS,
        extra_claims: Optional[Dict] = None,
    ) -> IssuedJwtSvid:
        parse_and_validate_spiffe_id(spiffe_id, expected_trust_domain=self.trust_domain)
        if is_production() and ttl_seconds > MAX_PROD_SVID_TTL_SECONDS:
            raise WorkloadIdentityError(
                f"JWT-SVID TTL {ttl_seconds}s exceeds production maximum ({MAX_PROD_SVID_TTL_SECONDS}s)."
            )
        if ttl_seconds <= 0:
            raise WorkloadIdentityError("JWT-SVID TTL must be positive.")

        now = int(time.time())
        jti = f"svid_{uuid.uuid4().hex}"
        header = {"alg": "HS256" if self.signer.provider == "dev-ephemeral" else "KMS-SHA256", "typ": "JWT-SVID", "kid": self.signer.key_id}
        claims: Dict = {
            "iss": f"https://spire.{self.trust_domain}",
            "sub": spiffe_id,
            "aud": audience,
            "tenant_id": tenant_id,
            "trust_domain": self.trust_domain,
            "jti": jti,
            "nbf": now,
            "iat": now,
            "exp": now + ttl_seconds,
        }
        if extra_claims:
            claims.update(extra_claims)

        enc_h = _b64url_encode(json.dumps(header, separators=(",", ":"), sort_keys=True).encode("utf-8"))
        enc_c = _b64url_encode(json.dumps(claims, separators=(",", ":"), sort_keys=True).encode("utf-8"))
        signing_input = f"{enc_h}.{enc_c}".encode("ascii")
        sig = _b64url_encode(self.signer.sign(signing_input))

        return IssuedJwtSvid(
            token=f"{enc_h}.{enc_c}.{sig}",
            spiffe_id=spiffe_id,
            audience=audience,
            trust_domain=self.trust_domain,
            jti=jti,
            iat=now,
            exp=now + ttl_seconds,
            key_id=self.signer.key_id,
            provider=self.signer.provider,
        )

    def verify_jwt_svid(self, token: str, *, expected_audience: Optional[str] = None) -> Dict:
        parts = (token or "").strip().split(".")
        if len(parts) != 3:
            raise WorkloadIdentityError("Malformed JWT-SVID token.")
        enc_h, enc_c, enc_s = parts
        signing_input = f"{enc_h}.{enc_c}".encode("ascii")
        try:
            sig = _b64url_decode(enc_s)
        except Exception as exc:
            raise WorkloadIdentityError("Invalid JWT-SVID signature encoding.") from exc

        if not self.signer.verify(signing_input, sig):
            raise WorkloadIdentityError("Invalid JWT-SVID signature.")

        try:
            claims = json.loads(_b64url_decode(enc_c).decode("utf-8"))
        except Exception as exc:
            raise WorkloadIdentityError("Invalid JWT-SVID claims payload.") from exc

        now = int(time.time())
        if int(claims.get("exp", 0)) <= now:
            raise WorkloadIdentityError("JWT-SVID has expired.")
        if int(claims.get("nbf", 0)) > now:
            raise WorkloadIdentityError("JWT-SVID is not yet valid.")

        sub = str(claims.get("sub", ""))
        parse_and_validate_spiffe_id(sub, expected_trust_domain=self.trust_domain)

        if expected_audience and claims.get("aud") != expected_audience:
            raise WorkloadIdentityError(
                f"JWT-SVID audience mismatch: got '{claims.get('aud')}', expected '{expected_audience}'."
            )

        jti = str(claims.get("jti", ""))
        if self.revocation.is_revoked(jti=jti, spiffe_id=sub):
            raise WorkloadIdentityError("JWT-SVID or workload identity has been revoked.")

        return claims


    def verify_sensitive_operation(
        self,
        *,
        jwt_svid: str,
        context: "WorkloadRequestContext",
        expected_audience: str,
    ) -> Dict:
        """Enforce expiry, revocation, trust domain, audience, and request context on sensitive operations."""
        claims = self.verify_jwt_svid(jwt_svid, expected_audience=expected_audience)
        if not context.trace_id or not context.request_id or not context.tenant_id:
            raise WorkloadIdentityError(
                "Sensitive operation requires trace_id, request_id, and tenant_id in WorkloadRequestContext."
            )
        parse_and_validate_spiffe_id(context.source_workload_id, expected_trust_domain=self.trust_domain)
        parse_and_validate_spiffe_id(context.destination_workload_id, expected_trust_domain=self.trust_domain)
        if self.revocation.is_revoked(jti=str(claims.get("jti", "")), spiffe_id=context.source_workload_id):
            raise WorkloadIdentityError("Source workload or JWT-SVID is revoked.")
        if context.source_workload_id != claims.get("sub"):
            raise WorkloadIdentityError(
                f"Context source_workload_id '{context.source_workload_id}' does not match JWT-SVID sub '{claims.get('sub')}'."
            )
        return claims


class SvidRotationManager:
    """Tracks and automatically rotates short-lived JWT-SVIDs before expiration."""

    def __init__(
        self,
        *,
        manager: JwtSvidManager,
        spiffe_id: str,
        audience: str,
        tenant_id: str,
        ttl_seconds: int = DEFAULT_SVID_TTL_SECONDS,
        rotate_at_ratio: float = 0.75,
    ):
        self.manager = manager
        self.spiffe_id = spiffe_id
        self.audience = audience
        self.tenant_id = tenant_id
        self.ttl_seconds = ttl_seconds
        self.rotate_at_ratio = rotate_at_ratio
        self._lock = threading.RLock()
        self._current: Optional[IssuedJwtSvid] = None
        self._callbacks: List[Callable[[IssuedJwtSvid], None]] = []
        self.rotation_count = 0

    def on_rotate(self, callback: Callable[[IssuedJwtSvid], None]) -> None:
        self._callbacks.append(callback)

    def get_svid(self, *, force_rotate: bool = False) -> IssuedJwtSvid:
        with self._lock:
            now = int(time.time())
            needs_rotate = force_rotate or self._current is None
            if not needs_rotate and self._current is not None:
                lifetime = max(1, self._current.exp - self._current.iat)
                elapsed = now - self._current.iat
                if elapsed >= lifetime * self.rotate_at_ratio or now >= self._current.exp:
                    needs_rotate = True
            if needs_rotate:
                self._current = self.manager.issue_jwt_svid(
                    spiffe_id=self.spiffe_id,
                    audience=self.audience,
                    tenant_id=self.tenant_id,
                    ttl_seconds=self.ttl_seconds,
                )
                self.rotation_count += 1
                for cb in self._callbacks:
                    cb(self._current)
            assert self._current is not None
            return self._current


# ------------------------------------------------------------------------------
# Canonical 11-Field Workload Request Context
# ------------------------------------------------------------------------------
@dataclass
class WorkloadRequestContext:
    """Every request across Walmerklx services carries these 11 canonical fields."""

    trace_id: str
    request_id: str
    tenant_id: str
    source_workload_id: str
    destination_workload_id: str
    agent_id: str = ""
    user_id: Optional[str] = None
    capability_id: str = ""
    policy_decision_id: str = ""
    parent_task_id: str = ""
    risk_classification: str = "LOW"

    def to_headers(self) -> Dict[str, str]:
        headers = {
            "X-Trace-ID": self.trace_id,
            "X-Request-ID": self.request_id,
            "X-Tenant-ID": self.tenant_id,
            "X-Source-Workload-ID": self.source_workload_id,
            "X-Destination-Workload-ID": self.destination_workload_id,
            "X-Agent-ID": self.agent_id,
            "X-Capability-ID": self.capability_id,
            "X-Policy-Decision-ID": self.policy_decision_id,
            "X-Parent-Task-ID": self.parent_task_id,
            "X-Risk-Classification": self.risk_classification,
        }
        if self.user_id:
            headers["X-User-ID"] = self.user_id
        return headers

    @classmethod
    def from_headers(
        cls,
        headers: Dict[str, str],
        *,
        destination_service: str,
        trust_domain: Optional[str] = None,
    ) -> "WorkloadRequestContext":
        lower = {k.lower(): v for k, v in headers.items()}
        td = trust_domain or get_trust_domain()
        risk = (lower.get("x-risk-classification") or "LOW").upper()
        if risk not in VALID_RISK_LEVELS:
            risk = "HIGH"
        return cls(
            trace_id=lower.get("x-trace-id") or f"trc_{uuid.uuid4().hex}",
            request_id=lower.get("x-request-id") or f"req_{uuid.uuid4().hex}",
            tenant_id=lower.get("x-tenant-id") or lower.get("x-verified-tenant-id") or "",
            source_workload_id=lower.get("x-source-workload-id") or format_spiffe_id("service", "external", td),
            destination_workload_id=lower.get("x-destination-workload-id")
            or format_spiffe_id("service", destination_service, td),
            agent_id=lower.get("x-agent-id") or "",
            user_id=lower.get("x-user-id") or lower.get("x-verified-subject") or None,
            capability_id=lower.get("x-capability-id") or "",
            policy_decision_id=lower.get("x-policy-decision-id") or "",
            parent_task_id=lower.get("x-parent-task-id") or "",
            risk_classification=risk,
        )
