"""Unit tests for identity validation and capability attenuation."""

from __future__ import annotations

import os
import time

import pytest

from mesh.capability import CapabilityManager, CapabilityVerificationError
from mesh.cert_manager import CertManager
from mesh.identity import IdentityManager, PeerRegistry
from walmerklx_platform.common.workload_identity import (
    EphemeralDevSigner,
    JwtSvidManager,
    RevocationRegistry,
    WorkloadIdentityError,
    format_spiffe_id,
    parse_and_validate_spiffe_id,
)

pytestmark = pytest.mark.unit


def _setup_cap_env(tmp_dir: str, monkeypatch):
    import mesh.identity as identity_mod

    cert_dir = os.path.join(tmp_dir, "certs")
    db_path = os.path.join(tmp_dir, "caps.db")
    monkeypatch.setattr(identity_mod, "_DB_PATH", db_path)
    identity_mod._init_nonces_db()
    cm = CertManager(cert_dir=cert_dir)
    issuer_id = IdentityManager("issuer_agent", cm, cert_dir=cert_dir)
    registry = PeerRegistry(cm)
    cap_mgr = CapabilityManager(issuer_id, registry, db_path=db_path)
    return issuer_id, cap_mgr


def test_identity_spiffe_validation_and_jwt_svid():
    spiffe_id = format_spiffe_id("agent", "analyst", "dev.walmerklx.internal")
    td, path = parse_and_validate_spiffe_id(spiffe_id, expected_trust_domain="dev.walmerklx.internal")
    assert td == "dev.walmerklx.internal"
    assert path == "agent/analyst"

    with pytest.raises(WorkloadIdentityError):
        parse_and_validate_spiffe_id("http://not-spiffe/agent/a", expected_trust_domain="dev.walmerklx.internal")
    with pytest.raises(WorkloadIdentityError):
        parse_and_validate_spiffe_id(spiffe_id, expected_trust_domain="prod.walmerklx.internal")

    rev = RevocationRegistry()
    mgr = JwtSvidManager(signer=EphemeralDevSigner(secret=b"unit-id-test-secret-32-bytes!!!!"), revocation=rev, trust_domain="dev.walmerklx.internal")
    aud = "spiffe://dev.walmerklx.internal/service/walmerklx-policy"
    svid = mgr.issue_jwt_svid(spiffe_id=spiffe_id, audience=aud, tenant_id="tenant-a", ttl_seconds=60)
    claims = mgr.verify_jwt_svid(svid.token, expected_audience=aud)
    assert claims["sub"] == spiffe_id
    assert claims["tenant_id"] == "tenant-a"


def test_capability_attenuation_restricts_scope_and_bounds_ttl(temp_workspace, monkeypatch):
    issuer, cap_mgr = _setup_cap_env(temp_workspace, monkeypatch)
    parent = cap_mgr.issue_capability(
        subject_did="did:walmerklx:parent",
        resource="ledger",
        action="read",
        scope={"tables": ["invoices", "payroll", "summary"], "max_rows": 100},
        secrecy="CONFIDENTIAL",
        integrity="HIGH",
        ttl_seconds=30,
    )

    # Valid attenuation: strict subset of tables and shorter TTL
    child = cap_mgr.delegate(
        parent,
        new_subject_did="did:walmerklx:child",
        restricted_scope={"tables": ["summary"]},
        ttl_seconds=3600,  # Must be capped to parent expiry (~30s)
    )
    assert child.capability.scope == {"tables": ["summary"]}
    assert child.capability.expires_at <= parent.capability.expires_at + 0.01
    assert len(child.capability.delegation_chain) == 1
    assert cap_mgr.verify_capability(child) is True

    # Attempting to add an unknown scope key MUST fail
    with pytest.raises(CapabilityVerificationError, match="not in parent scope"):
        cap_mgr.delegate(parent, "did:walmerklx:evil", {"tables": ["summary"], "admin": True}, ttl_seconds=10)

    # Attempting to widen list values MUST fail
    with pytest.raises(CapabilityVerificationError, match="exceeds parent"):
        cap_mgr.delegate(parent, "did:walmerklx:evil", {"tables": ["summary", "secrets"]}, ttl_seconds=10)


def test_capability_revocation_and_agent_block(temp_workspace, monkeypatch):
    _, cap_mgr = _setup_cap_env(temp_workspace, monkeypatch)
    cap = cap_mgr.issue_capability(
        subject_did="did:walmerklx:worker_1",
        resource="docs",
        action="read",
        scope={"folder": "public"},
        secrecy="INTERNAL",
        integrity="HIGH",
        ttl_seconds=60,
    )
    cap_mgr.revoke(cap)
    assert cap_mgr.verify_capability(cap) is False

    cap2 = cap_mgr.issue_capability(
        subject_did="did:walmerklx:compromised",
        resource="docs",
        action="read",
        scope={"folder": "public"},
        secrecy="INTERNAL",
        integrity="HIGH",
        ttl_seconds=60,
    )
    cap_mgr.block_agent("did:walmerklx:compromised")
    assert cap_mgr.is_agent_blocked("did:walmerklx:compromised") is True
    assert cap_mgr.verify_capability(cap2) is False
