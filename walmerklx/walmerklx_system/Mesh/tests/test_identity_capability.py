"""
Segment 3 — Identity & Capability Security Tests

Tests all security constraints defined in SEGMENT 3 of the Walmerklx bdf spec:
  - Valid capability issuance and verification
  - Forged capability rejection (tampered payload)
  - Expired capability rejection
  - Replayed capability rejection (same nonce twice)
  - Wrong agent rejection
  - Wrong resource rejection
  - Wrong action rejection
  - Scope escalation rejection during delegation
"""

import sys
import os
import time
import copy
import pytest

# Ensure the src package is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from mesh.cert_manager import CertManager
from mesh.identity import IdentityManager, _used_nonces
from mesh.capability import CapabilityManager, CapabilityVerificationError, SignedCapability, Capability


@pytest.fixture()
def cert_dir(tmp_path_factory):
    return str(tmp_path_factory.mktemp("certs"))


@pytest.fixture()
def ca(cert_dir):
    return CertManager(cert_dir=cert_dir)


@pytest.fixture()
def issuer_identity(ca, cert_dir):
    return IdentityManager(name="issuer_agent", cert_manager=ca, cert_dir=cert_dir)


@pytest.fixture()
def subject_identity(ca, cert_dir):
    return IdentityManager(name="subject_agent", cert_manager=ca, cert_dir=cert_dir)


@pytest.fixture()
def delegate_identity(ca, cert_dir):
    return IdentityManager(name="delegate_agent", cert_manager=ca, cert_dir=cert_dir)


@pytest.fixture()
def cap_manager(issuer_identity, ca):
    from mesh.identity import PeerRegistry
    registry = PeerRegistry(cert_manager=ca)
    return CapabilityManager(identity=issuer_identity, registry=registry)


# --------------------------------------------------------------------------
# Helper
# --------------------------------------------------------------------------

def make_cap(cap_manager, subject_did="did:walmerklx:subject", ttl=60):
    return cap_manager.issue_capability(
        subject_did=subject_did,
        resource="llm_model",
        action="chat_completion",
        scope={"operations": ["read", "write"]},
        secrecy="CONFIDENTIAL",
        integrity="HIGH",
        ttl_seconds=ttl,
    )


# --------------------------------------------------------------------------
# 1. Valid capability
# --------------------------------------------------------------------------

def test_valid_capability(cap_manager):
    """A correctly issued and signed capability must verify successfully."""
    _used_nonces.clear()
    signed = make_cap(cap_manager)
    assert cap_manager.verify_capability(signed), "Valid capability must be accepted."


# --------------------------------------------------------------------------
# 2. Forged capability (tampered payload)
# --------------------------------------------------------------------------

def test_forged_capability_rejected(cap_manager):
    """
    If an attacker tampers with any field in the capability, the signature
    verification must fail and verify_capability must return False.
    """
    _used_nonces.clear()
    signed = make_cap(cap_manager)

    # Deep-copy and tamper
    tampered = signed.model_copy(deep=True)
    tampered.capability.resource = "secret_resource"

    assert not cap_manager.verify_capability(tampered), (
        "Tampered capability must be rejected."
    )


# --------------------------------------------------------------------------
# 3. Expired capability
# --------------------------------------------------------------------------

def test_expired_capability_rejected(cap_manager):
    """A capability issued with a TTL in the past must be rejected."""
    _used_nonces.clear()
    signed = make_cap(cap_manager, ttl=-1)  # already expired

    assert not cap_manager.verify_capability(signed), (
        "Expired capability must be rejected."
    )


# --------------------------------------------------------------------------
# 4. Replayed capability (same nonce reused)
# --------------------------------------------------------------------------

def test_replayed_capability_rejected(cap_manager):
    """
    A valid capability must be accepted on the first use, but rejected on
    the second use because its nonce has already been recorded.
    """
    _used_nonces.clear()
    signed = make_cap(cap_manager)

    # First use succeeds
    result1 = cap_manager.verify_capability(signed)
    # Second use must be denied as replay (nonce already recorded)
    result2 = cap_manager.verify_capability(signed)

    assert result1, f"First use of a valid capability must be accepted. Capability nonce={signed.capability.nonce}"
    assert not result2, "Replay of a capability (same nonce) must be rejected."


# --------------------------------------------------------------------------
# 5. Wrong agent (subject_did mismatch)
# --------------------------------------------------------------------------

def test_wrong_agent_rejected(cap_manager):
    """
    A capability issued to agent A must not be accepted as if issued to agent B.
    Tampering the subject_did invalidates the signature.
    """
    _used_nonces.clear()
    signed = make_cap(cap_manager, subject_did="did:walmerklx:legitimate")

    # Tamper subject_did
    tampered = signed.model_copy(deep=True)
    tampered.capability.subject_did = "did:walmerklx:attacker"

    assert not cap_manager.verify_capability(tampered), (
        "Capability must be rejected when subject_did is tampered."
    )


# --------------------------------------------------------------------------
# 6. Wrong resource
# --------------------------------------------------------------------------

def test_wrong_resource_rejected(cap_manager):
    """
    Tampering the resource field must invalidate the signature.
    """
    _used_nonces.clear()
    signed = make_cap(cap_manager)

    tampered = signed.model_copy(deep=True)
    tampered.capability.resource = "unauthorized_resource"

    assert not cap_manager.verify_capability(tampered), (
        "Capability must be rejected when resource is tampered."
    )


# --------------------------------------------------------------------------
# 7. Wrong action
# --------------------------------------------------------------------------

def test_wrong_action_rejected(cap_manager):
    """
    Tampering the action field must invalidate the signature.
    """
    _used_nonces.clear()
    signed = make_cap(cap_manager)

    tampered = signed.model_copy(deep=True)
    tampered.capability.action = "delete"

    assert not cap_manager.verify_capability(tampered), (
        "Capability must be rejected when action is tampered."
    )


# --------------------------------------------------------------------------
# 8. Scope escalation during delegation
# --------------------------------------------------------------------------

def test_scope_escalation_rejected(cap_manager, delegate_identity):
    """
    A delegate must not claim scopes that the parent capability does not grant.
    """
    _used_nonces.clear()
    # Issue parent capability with restricted operations
    parent = cap_manager.issue_capability(
        subject_did=cap_manager.identity.did,
        resource="llm_model",
        action="chat_completion",
        scope={"operations": ["read"]},
        secrecy="CONFIDENTIAL",
        integrity="HIGH",
        ttl_seconds=120,
    )

    # Attempt to delegate with escalated scope (adding 'delete' not in parent)
    with pytest.raises(CapabilityVerificationError, match="Scope escalation denied"):
        cap_manager.delegate(
            parent_signed_cap=parent,
            new_subject_did=delegate_identity.did,
            restricted_scope={"operations": ["read", "delete"]},
            ttl_seconds=60,
        )


# --------------------------------------------------------------------------
# 9. Valid delegation
# --------------------------------------------------------------------------

def test_valid_delegation(cap_manager, delegate_identity):
    """
    A valid delegation within scope bounds must produce a verifiable capability.
    """
    _used_nonces.clear()
    parent = cap_manager.issue_capability(
        subject_did=cap_manager.identity.did,
        resource="llm_model",
        action="chat_completion",
        scope={"operations": ["read", "write"]},
        secrecy="CONFIDENTIAL",
        integrity="HIGH",
        ttl_seconds=120,
    )

    delegated = cap_manager.delegate(
        parent_signed_cap=parent,
        new_subject_did=delegate_identity.did,
        restricted_scope={"operations": ["read"]},
        ttl_seconds=60,
    )

    assert cap_manager.verify_capability(delegated), (
        "A validly delegated capability must be accepted."
    )
    assert delegated.capability.subject_did == delegate_identity.did
    assert len(delegated.capability.delegation_chain) == 1


# --------------------------------------------------------------------------
# 10. Revoked capability
# --------------------------------------------------------------------------

def test_revoked_capability_rejected(cap_manager):
    """
    After explicit revocation, further verification must be denied.
    """
    _used_nonces.clear()
    signed = make_cap(cap_manager)

    # Revoke before any verification
    cap_manager.revoke(signed)

    assert not cap_manager.verify_capability(signed), (
        "Revoked capability must be rejected."
    )


# --------------------------------------------------------------------------
# 11. Persistent identity loading
# --------------------------------------------------------------------------

def test_identity_persistence(ca, cert_dir):
    """
    The same DID must be reloaded from disk across two IdentityManager instantiations.
    """
    im1 = IdentityManager(name="persistent_test_agent", cert_manager=ca, cert_dir=cert_dir)
    did1 = im1.did

    im2 = IdentityManager(name="persistent_test_agent", cert_manager=ca, cert_dir=cert_dir)
    did2 = im2.did

    assert did1 == did2, "Identity must be persistent across restarts."


# --------------------------------------------------------------------------
# 12. Credential rotation
# --------------------------------------------------------------------------

def test_credential_rotation(ca, cert_dir):
    """
    After rotation, the cert PEM must change but the DID must remain the same.
    """
    im = IdentityManager(name="rotation_test_agent", cert_manager=ca, cert_dir=cert_dir)
    original_pem = im.cert_pem
    original_did = im.did

    im.rotate_credentials()

    assert im.did == original_did, "DID must remain unchanged after rotation."
    assert im.cert_pem != original_pem, "Cert PEM must change after rotation."
