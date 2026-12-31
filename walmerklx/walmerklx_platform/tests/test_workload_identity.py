"""Comprehensive tests for SPIFFE/SPIRE workload identity, JWT-SVIDs, KMS/HSM, rotation & 11-field context."""

from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import time

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from walmerklx_platform.common.auth import create_signed_token, strip_untrusted_identity_headers
from walmerklx_platform.common.workload_identity import (
    CloudKmsSigner,
    ENVIRONMENT_TRUST_DOMAINS,
    EphemeralDevSigner,
    JwtSvidManager,
    RevocationRegistry,
    SvidRotationManager,
    WorkloadIdentityError,
    WorkloadRequestContext,
    assert_no_container_private_keys,
    format_spiffe_id,
    get_active_signer,
    get_trust_domain,
    parse_and_validate_spiffe_id,
)


def test_separate_trust_domains_per_environment(monkeypatch):
    monkeypatch.delenv("SPIFFE_TRUST_DOMAIN", raising=False)
    monkeypatch.setenv("WALMERKLX_ENV", "development")
    assert get_trust_domain() == "dev.walmerklx.internal"

    monkeypatch.setenv("WALMERKLX_ENV", "staging")
    assert get_trust_domain() == "staging.walmerklx.internal"

    monkeypatch.setenv("WALMERKLX_ENV", "production")
    assert get_trust_domain() == "prod.walmerklx.internal"

    assert len(set(ENVIRONMENT_TRUST_DOMAINS.values())) == 3

    # Production MUST reject reusing dev or staging trust domains
    monkeypatch.setenv("SPIFFE_TRUST_DOMAIN", "dev.walmerklx.internal")
    with pytest.raises(WorkloadIdentityError, match="non-production trust domain"):
        get_trust_domain()


def test_spiffe_id_validation_rejects_cross_trust_domain():
    sid = format_spiffe_id("service", "walmerklx-policy", "prod.walmerklx.internal")
    assert sid == "spiffe://prod.walmerklx.internal/service/walmerklx-policy"

    td, path = parse_and_validate_spiffe_id(sid, expected_trust_domain="prod.walmerklx.internal")
    assert td == "prod.walmerklx.internal"
    assert path == "service/walmerklx-policy"

    with pytest.raises(WorkloadIdentityError, match="Trust domain mismatch"):
        parse_and_validate_spiffe_id(sid, expected_trust_domain="dev.walmerklx.internal")


def test_jwt_svid_issue_verify_expiry_audience_and_revocation():
    revocation = RevocationRegistry()
    signer = EphemeralDevSigner(secret=b"unit-test-secret-bytes-32-chars!!")
    mgr = JwtSvidManager(signer=signer, revocation=revocation, trust_domain="dev.walmerklx.internal")

    src = "spiffe://dev.walmerklx.internal/service/walmerklx-gateway"
    aud = "spiffe://dev.walmerklx.internal/service/walmerklx-policy"
    issued = mgr.issue_jwt_svid(spiffe_id=src, audience=aud, tenant_id="tenant-a", ttl_seconds=60)

    claims = mgr.verify_jwt_svid(issued.token, expected_audience=aud)
    assert claims["sub"] == src
    assert claims["aud"] == aud
    assert claims["tenant_id"] == "tenant-a"

    # Wrong audience rejected
    with pytest.raises(WorkloadIdentityError, match="audience mismatch"):
        mgr.verify_jwt_svid(issued.token, expected_audience="spiffe://dev.walmerklx.internal/service/other")

    # Revoked JTI rejected immediately
    revocation.revoke_jti(issued.jti)
    with pytest.raises(WorkloadIdentityError, match="revoked"):
        mgr.verify_jwt_svid(issued.token, expected_audience=aud)

    # Revoked workload SPIFFE ID rejected even for newly issued SVID
    fresh = mgr.issue_jwt_svid(spiffe_id=src, audience=aud, tenant_id="tenant-a", ttl_seconds=60)
    revocation.revoke_workload(src)
    with pytest.raises(WorkloadIdentityError, match="revoked"):
        mgr.verify_jwt_svid(fresh.token, expected_audience=aud)


def test_automatic_svid_rotation_triggers_callbacks():
    signer = EphemeralDevSigner(secret=b"unit-test-rotation-secret-32-byte")
    mgr = JwtSvidManager(signer=signer, trust_domain="dev.walmerklx.internal")
    rotator = SvidRotationManager(
        manager=mgr,
        spiffe_id="spiffe://dev.walmerklx.internal/service/walmerklx-agent-orchestrator",
        audience="spiffe://dev.walmerklx.internal/service/walmerklx-tool-gateway",
        tenant_id="tenant-a",
        ttl_seconds=60,
    )
    seen = []
    rotator.on_rotate(lambda s: seen.append(s.jti))

    first = rotator.get_svid()
    second = rotator.get_svid(force_rotate=True)
    assert first.jti != second.jti
    assert rotator.rotation_count == 2
    assert seen == [first.jti, second.jti]


def test_production_requires_kms_and_blocks_ephemeral_signer(monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "production")
    monkeypatch.delenv("WALMERKLX_KMS_PROVIDER", raising=False)
    monkeypatch.delenv("WALMERKLX_KMS_KEY_ID", raising=False)

    with pytest.raises(WorkloadIdentityError, match="EphemeralDevSigner is strictly forbidden"):
        EphemeralDevSigner()

    with pytest.raises(WorkloadIdentityError, match="Cloud KMS or HSM"):
        get_active_signer()

    # Valid Cloud KMS signer config constructs without exposing private key material
    kms = CloudKmsSigner(provider="aws-kms", key_id="arn:aws:kms:us-east-1:123456789012:key/abc-123")
    assert kms.provider == "aws-kms"


def test_container_private_key_hygiene_fails_closed_in_prod(monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "production")
    with tempfile.TemporaryDirectory() as tmp:
        key_path = os.path.join(tmp, "service_key.pem")
        with open(key_path, "w", encoding="utf-8") as f:
            f.write("dummy")
        with pytest.raises(WorkloadIdentityError, match="Forbidden long-lived private key files"):
            assert_no_container_private_keys([tmp])


def test_all_11_request_context_fields_and_header_sanitization():
    ctx = WorkloadRequestContext(
        trace_id="trc_123",
        request_id="req_456",
        tenant_id="tenant-alpha",
        source_workload_id="spiffe://dev.walmerklx.internal/service/walmerklx-gateway",
        destination_workload_id="spiffe://dev.walmerklx.internal/service/walmerklx-policy",
        agent_id="spiffe://dev.walmerklx.internal/agent/finance_agent",
        user_id="alice@example.com",
        capability_id="cap_789",
        policy_decision_id="pol_321",
        parent_task_id="task_000",
        risk_classification="HIGH",
    )
    headers = ctx.to_headers()
    assert len(headers) == 11

    parsed = WorkloadRequestContext.from_headers(headers, destination_service="walmerklx-policy")
    assert parsed == ctx

    cleaned = strip_untrusted_identity_headers(headers)
    assert "X-Source-Workload-ID" not in cleaned
    assert "X-Policy-Decision-ID" not in cleaned
    assert "X-Capability-ID" not in cleaned
    assert "X-Tenant-ID" not in cleaned


def test_identity_service_jwt_svid_endpoints(monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "development")
    monkeypatch.setenv("WALMERKLX_AUTH_SECRET", "test-secret-key-at-least-32-characters-long")
    monkeypatch.delenv("SPIFFE_TRUST_DOMAIN", raising=False)

    main_path = os.path.join(REPO_ROOT, "walmerklx-identity", "main.py")
    spec = importlib.util.spec_from_file_location("identity_svid_test_mod", main_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["identity_svid_test_mod"] = mod
    spec.loader.exec_module(mod)
    client = TestClient(mod.app)

    tok = create_signed_token(sub="admin", tenant_id="tenant-a", scopes=("identity:write", "identity:read"))
    hdrs = {"Authorization": f"Bearer {tok}"}

    td_resp = client.get("/v1/trust-domain", headers=hdrs)
    assert td_resp.status_code == 200
    assert td_resp.json()["trust_domain"] == "dev.walmerklx.internal"

    issue_resp = client.post(
        "/v1/svid/jwt/issue",
        headers=hdrs,
        json={
            "tenant_id": "tenant-a",
            "spiffe_id": "spiffe://dev.walmerklx.internal/service/walmerklx-gateway",
            "audience": "spiffe://dev.walmerklx.internal/service/walmerklx-policy",
            "ttl_seconds": 120,
        },
    )
    assert issue_resp.status_code == 200
    issued = issue_resp.json()

    verify_ok = client.post(
        "/v1/svid/jwt/verify",
        json={
            "token": issued["token"],
            "expected_audience": "spiffe://dev.walmerklx.internal/service/walmerklx-policy",
        },
    )
    assert verify_ok.status_code == 200
    assert verify_ok.json()["valid"] is True

    # Revoke and confirm immediate rejection
    rev = client.post("/v1/svid/revoke", headers=hdrs, json={"tenant_id": "tenant-a", "jti": issued["jti"]})
    assert rev.status_code == 200
    verify_revoked = client.post(
        "/v1/svid/jwt/verify",
        json={
            "token": issued["token"],
            "expected_audience": "spiffe://dev.walmerklx.internal/service/walmerklx-policy",
        },
    )
    assert verify_revoked.status_code == 401


def test_spire_configs_exist_for_all_environments():
    for rel in (
        "deploy/spire/dev-server.conf",
        "deploy/spire/staging-server.conf",
        "deploy/spire/prod-server.conf",
        "deploy/spire/registration-entries.sh",
        "docs/WORKLOAD_IDENTITY.md",
    ):
        assert os.path.exists(os.path.join(REPO_ROOT, rel)), f"Missing {rel}"


def test_local_cert_manager_blocked_in_production_and_spiffe_enforce(monkeypatch):
    identity_dir = os.path.join(REPO_ROOT, "walmerklx-identity")
    if identity_dir not in sys.path:
        sys.path.insert(0, identity_dir)
    from mesh.cert_manager import CertManager

    with tempfile.TemporaryDirectory() as tmp:
        monkeypatch.setenv("WALMERKLX_ENV", "production")
        monkeypatch.delenv("SPIFFE_ENFORCE", raising=False)
        with pytest.raises(RuntimeError, match="Local CA .* forbidden"):
            CertManager(cert_dir=tmp)

        monkeypatch.setenv("WALMERKLX_ENV", "development")
        monkeypatch.setenv("SPIFFE_ENFORCE", "true")
        with pytest.raises(RuntimeError, match="Local CA .* forbidden"):
            CertManager(cert_dir=tmp)


def test_spiffe_cert_manager_ecdsa_revocation_and_in_memory_identity(monkeypatch):
    import datetime
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID

    identity_dir = os.path.join(REPO_ROOT, "walmerklx-identity")
    if identity_dir not in sys.path:
        sys.path.insert(0, identity_dir)
    from mesh.identity import IdentityManager
    from mesh.spiffe_cert_manager import SpiffeCertManager

    monkeypatch.setenv("WALMERKLX_ENV", "development")
    monkeypatch.delenv("SPIFFE_TRUST_DOMAIN", raising=False)

    now = datetime.datetime.now(datetime.timezone.utc)
    ca_key = ec.generate_private_key(ec.SECP256R1())
    ca_subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "SPIRE Root CA")])
    ca_cert = (
        x509.CertificateBuilder()
        .subject_name(ca_subject)
        .issuer_name(ca_subject)
        .public_key(ca_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(hours=1))
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .sign(ca_key, hashes.SHA256())
    )

    leaf_key = ec.generate_private_key(ec.SECP256R1())
    spiffe_uri = "spiffe://dev.walmerklx.internal/service/walmerklx-gateway"
    leaf_cert = (
        x509.CertificateBuilder()
        .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "walmerklx-gateway")]))
        .issuer_name(ca_subject)
        .public_key(leaf_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(minutes=15))
        .add_extension(x509.SubjectAlternativeName([x509.UniformResourceIdentifier(spiffe_uri)]), critical=False)
        .sign(ca_key, hashes.SHA256())
    )
    no_san_cert = (
        x509.CertificateBuilder()
        .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "no-san")]))
        .issuer_name(ca_subject)
        .public_key(leaf_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(minutes=15))
        .sign(ca_key, hashes.SHA256())
    )

    class _FakeSvid:
        spiffe_id = spiffe_uri
        leaf = leaf_cert
        cert = leaf_cert
        cert_chain = [leaf_cert]
        private_key = leaf_key

    class _FakeBundle:
        x509_authorities = [ca_cert]

    class _FakeSource:
        svid = _FakeSvid()

        def get_bundle_for_trust_domain(self, _td):
            return _FakeBundle()

        def subscribe_for_updates(self, _cb):
            pass

    revocation = RevocationRegistry()
    with tempfile.TemporaryDirectory() as tmp:
        mgr = SpiffeCertManager(cert_dir=tmp, x509_source=_FakeSource(), revocation_registry=revocation)
        assert mgr.trust_domain == "dev.walmerklx.internal"

        leaf_pem = leaf_cert.public_bytes(serialization.Encoding.PEM).decode("utf-8")
        no_san_pem = no_san_cert.public_bytes(serialization.Encoding.PEM).decode("utf-8")
        assert mgr.verify_cert(leaf_pem, expected_spiffe_id=spiffe_uri) is True
        assert mgr.verify_cert(no_san_pem) is False

        # IdentityManager in SPIFFE mode never writes agent_key.pem to disk
        ident = IdentityManager("walmerklx-gateway", mgr, cert_dir=tmp)
        assert ident.did == spiffe_uri
        assert not os.path.exists(os.path.join(tmp, "walmerklx-gateway", "agent_key.pem"))

        # Revocation rejects immediately
        revocation.revoke_workload(spiffe_uri)
        assert mgr.verify_cert(leaf_pem, expected_spiffe_id=spiffe_uri) is False


def test_verify_sensitive_operation_enforces_context_and_revocation():
    revocation = RevocationRegistry()
    signer = EphemeralDevSigner(secret=b"unit-test-sensitive-op-secret-32")
    mgr = JwtSvidManager(signer=signer, revocation=revocation, trust_domain="dev.walmerklx.internal")
    src = "spiffe://dev.walmerklx.internal/service/walmerklx-gateway"
    dst = "spiffe://dev.walmerklx.internal/service/walmerklx-tool-gateway"
    issued = mgr.issue_jwt_svid(spiffe_id=src, audience=dst, tenant_id="tenant-a", ttl_seconds=60)

    ctx = WorkloadRequestContext(
        trace_id="trc_1",
        request_id="req_1",
        tenant_id="tenant-a",
        source_workload_id=src,
        destination_workload_id=dst,
        agent_id="spiffe://dev.walmerklx.internal/agent/finance_agent",
        user_id="alice",
        capability_id="cap_1",
        policy_decision_id="pol_1",
        parent_task_id="task_1",
        risk_classification="HIGH",
    )
    claims = mgr.verify_sensitive_operation(jwt_svid=issued.token, context=ctx, expected_audience=dst)
    assert claims["sub"] == src

    # Mismatched source_workload_id rejected
    spoofed = WorkloadRequestContext(
        trace_id="trc_1",
        request_id="req_1",
        tenant_id="tenant-a",
        source_workload_id="spiffe://dev.walmerklx.internal/service/other",
        destination_workload_id=dst,
    )
    with pytest.raises(WorkloadIdentityError, match="does not match JWT-SVID sub"):
        mgr.verify_sensitive_operation(jwt_svid=issued.token, context=spoofed, expected_audience=dst)

    # Revoked workload rejected
    revocation.revoke_workload(src)
    with pytest.raises(WorkloadIdentityError, match="revoked"):
        mgr.verify_sensitive_operation(jwt_svid=issued.token, context=ctx, expected_audience=dst)


def test_service_runtime_propagates_all_11_context_headers(monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "development")
    from walmerklx_platform.common.service_runtime import create_service_app

    app = create_service_app(service_name="walmerklx-test-svc", description="test")
    client = TestClient(app)

    ctx = WorkloadRequestContext(
        trace_id="trc_abc",
        request_id="req_def",
        tenant_id="tenant-z",
        source_workload_id="spiffe://dev.walmerklx.internal/service/walmerklx-gateway",
        destination_workload_id="spiffe://dev.walmerklx.internal/service/walmerklx-test-svc",
        agent_id="spiffe://dev.walmerklx.internal/agent/test_agent",
        user_id="bob",
        capability_id="cap_xyz",
        policy_decision_id="pol_uvw",
        parent_task_id="task_999",
        risk_classification="MEDIUM",
    )
    resp = client.get("/health", headers=ctx.to_headers())
    assert resp.status_code == 200
    for k, v in ctx.to_headers().items():
        assert resp.headers.get(k) == v
