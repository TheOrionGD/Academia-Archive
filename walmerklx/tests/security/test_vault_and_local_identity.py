"""Security tests for local Vault Transit signer and SPIFFE identity rejection."""

from __future__ import annotations

import http.server
import json
import threading
import time

import pytest

from walmerklx_platform.common.workload_identity import (
    JwtSvidManager,
    RevocationRegistry,
    VaultTransitSigner,
    WorkloadIdentityError,
    get_active_signer,
)


class _MockVaultHandler(http.server.BaseHTTPRequestHandler):
    expected_token = "test-vault-token-local"
    valid_key = "walmerklx-staging-signing"

    def log_message(self, format, *args):  # noqa: A002
        return

    def do_POST(self):
        token = self.headers.get("X-Vault-Token", "")
        if token != self.expected_token:
            self.send_response(403)
            self.end_headers()
            self.wfile.write(b'{"errors":["permission denied"]}')
            return
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        if self.path == f"/v1/transit/sign/{self.valid_key}":
            resp = {"data": {"signature": f"vault:v1:sig:{body.get('input', '')[:8]}"}}
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(resp).encode("utf-8"))
            return
        if self.path == f"/v1/transit/verify/{self.valid_key}":
            valid = str(body.get("signature", "")).startswith("vault:v1:sig:")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"data": {"valid": valid}}).encode("utf-8"))
            return
        self.send_response(404)
        self.end_headers()
        self.wfile.write(b'{"errors":["key not found"]}')


@pytest.fixture
def mock_vault():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _MockVaultHandler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        srv.shutdown()
        srv.server_close()


@pytest.mark.security
def test_vault_sign_verify_and_audit_record(mock_vault, monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "staging")
    signer = VaultTransitSigner(
        key_id="walmerklx-staging-signing",
        vault_addr=mock_vault,
        vault_token="test-vault-token-local",
    )
    sig = signer.sign(b"hello-walmerklx")
    assert sig.startswith(b"vault:v1:sig:")
    assert signer.verify(b"hello-walmerklx", sig) is True
    assert signer.audit_records == [
        {"operation": "sign", "provider": "vault", "key_id": "walmerklx-staging-signing", "outcome": "ALLOW"},
        {"operation": "verify", "provider": "vault", "key_id": "walmerklx-staging-signing", "outcome": "ALLOW"},
    ]


@pytest.mark.security
def test_vault_unauthorized_and_invalid_key_fail_closed(mock_vault, monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "staging")
    unauth = VaultTransitSigner(key_id="walmerklx-staging-signing", vault_addr=mock_vault, vault_token="bad-token")
    with pytest.raises(WorkloadIdentityError, match="HTTP 403"):
        unauth.sign(b"payload")
    assert unauth.audit_records[-1]["outcome"] == "DENY"

    bad_key = VaultTransitSigner(key_id="nonexistent-key", vault_addr=mock_vault, vault_token="test-vault-token-local")
    with pytest.raises(WorkloadIdentityError, match="HTTP 404"):
        bad_key.sign(b"payload")


@pytest.mark.security
def test_vault_unavailable_fails_closed(monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "staging")
    signer = VaultTransitSigner(
        key_id="walmerklx-staging-signing",
        vault_addr="http://127.0.0.1:1",
        vault_token="test-vault-token-local",
        timeout_s=0.5,
    )
    with pytest.raises(WorkloadIdentityError, match="unavailable"):
        signer.sign(b"payload")


@pytest.mark.security
def test_production_rejects_local_vault_provider(monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "production")
    monkeypatch.setenv("WALMERKLX_KMS_PROVIDER", "vault")
    monkeypatch.setenv("WALMERKLX_KMS_KEY_ID", "walmerklx-staging-signing")
    monkeypatch.setenv("VAULT_TOKEN", "test-vault-token-local")
    with pytest.raises(WorkloadIdentityError, match="forbidden in production"):
        get_active_signer()


@pytest.mark.security
def test_expired_and_revoked_spiffe_svid_rejected(monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "staging")
    rev = RevocationRegistry()
    mgr = JwtSvidManager(trust_domain="staging.walmerklx.internal", revocation=rev)

    expired = mgr.issue_jwt_svid(
        spiffe_id="spiffe://staging.walmerklx.internal/service/walmerklx-gateway",
        audience="walmerklx-policy",
        tenant_id="tenant-staging",
        ttl_seconds=1,
    )
    time.sleep(1.1)
    with pytest.raises(WorkloadIdentityError, match="expired"):
        mgr.verify_jwt_svid(expired.token, expected_audience="walmerklx-policy")

    active = mgr.issue_jwt_svid(
        spiffe_id="spiffe://staging.walmerklx.internal/service/walmerklx-policy",
        audience="walmerklx-audit",
        tenant_id="tenant-staging",
        ttl_seconds=60,
    )
    rev.revoke_jti(active.jti)
    with pytest.raises(WorkloadIdentityError, match="revoked"):
        mgr.verify_jwt_svid(active.token, expected_audience="walmerklx-audit")
