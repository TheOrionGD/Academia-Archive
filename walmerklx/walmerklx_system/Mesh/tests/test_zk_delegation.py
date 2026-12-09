import os
import sys
import time
import pytest

# Ensure Mesh/src is on sys.path
_TEST_DIR = os.path.dirname(os.path.abspath(__file__))
_SRC_DIR = os.path.normpath(os.path.join(_TEST_DIR, "..", "src"))
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from mesh.zk_delegation import (
    ZKDelegationProver,
    ZKDelegationVerifier,
    ZKDelegationWitness,
    ZKDelegationProof,
    ZKDelegationError,
    PoseidonHasher,
    BN254_FIELD_ORDER,
    string_to_field_element,
    poseidon_hash,
)
from mesh.capability import CapabilityManager, SignedCapability
from mesh.identity import IdentityManager, PeerRegistry
from mesh.cert_manager import CertManager
from mesh.delegation import DelegationManager, ZKDelegatedCapability, DelegationException


@pytest.fixture
def cert_mgr():
    certs_dir = os.path.normpath(os.path.join(_TEST_DIR, "..", "..", "certs"))
    return CertManager(cert_dir=certs_dir)


@pytest.fixture
def identity_mgr(cert_mgr):
    return IdentityManager(name="TestAgent_Delegator", cert_manager=cert_mgr)


@pytest.fixture
def capability_mgr(identity_mgr, cert_mgr):
    registry = PeerRegistry(cert_manager=cert_mgr)
    return CapabilityManager(identity_mgr, registry)


@pytest.fixture
def delegation_mgr(capability_mgr):
    return DelegationManager(capability_mgr)


def test_poseidon_hasher_deterministic_and_bounded():
    hasher = PoseidonHasher()
    h1 = hasher.hash_elements(12345, 67890)
    h2 = hasher.hash_elements(12345, 67890)
    assert h1 == h2
    assert 0 <= h1 < BN254_FIELD_ORDER

    f1 = hasher.hash_string_to_field("did:walmerklx:agent1")
    f2 = hasher.hash_string_to_field("did:walmerklx:agent1")
    assert f1 == f2
    assert 0 <= f1 < BN254_FIELD_ORDER
    assert hasher.hash_string_to_field("did:walmerklx:agent2") != f1


def test_zk_proof_generation_and_verification_direct():
    """Validates direct NIZKPoK witness creation, proof synthesis, and verification."""
    delegator_secret = 0xdeadbeefc001cafe1234567890abcdef1234567890abcdef1234567890abcdef % BN254_FIELD_ORDER
    delegator_nonce = 0x1111222233334444555566667777888899990000aaaabbbbccccddddeeeeffff % BN254_FIELD_ORDER
    delegatee_did = "did:walmerklx:worker"

    parent_mask = 0b1111  # Permissions: read, write, execute, admin
    child_mask = 0b0011   # Attenuated: read, write

    parent_expiry = time.time() + 3600
    child_expiry = time.time() + 1800

    witness = ZKDelegationWitness(
        parent_capability_secret=delegator_secret,
        parent_permission_mask=parent_mask,
        parent_expiry=parent_expiry,
        delegation_nonce=delegator_nonce,
        delegatee_did=delegatee_did,
        delegatee_permission_mask=child_mask,
        expiry_timestamp=child_expiry,
    )

    proof = ZKDelegationProver.generate_proof(witness)
    assert proof.delegatee_did == delegatee_did
    assert proof.delegatee_permission_mask == child_mask
    assert proof.public_delegation_commitment.startswith("0x")

    # Verification must succeed
    assert ZKDelegationVerifier.verify_proof(proof) is True
    # Verification with matching DID and permission mask must succeed
    assert ZKDelegationVerifier.verify_proof(proof, expected_did=delegatee_did, expected_permission_mask=child_mask) is True


def test_zk_rejection_on_scope_escalation():
    """Prover must cryptographically reject scope escalation (requesting bits not held by parent)."""
    parent_mask = 0b0001  # Read-only
    escalated_mask = 0b0011  # Read + Write (escalation attempt!)

    witness = ZKDelegationWitness(
        parent_capability_secret=12345,
        parent_permission_mask=parent_mask,
        parent_expiry=time.time() + 3600,
        delegation_nonce=67890,
        delegatee_did="did:walmerklx:subagent",
        delegatee_permission_mask=escalated_mask,
        expiry_timestamp=time.time() + 1800,
    )

    with pytest.raises(ZKDelegationError, match="Scope escalation violation"):
        ZKDelegationProver.generate_proof(witness)


def test_zk_rejection_on_temporal_extension():
    """Prover must reject any attempt to issue a delegation outlasting the parent capability."""
    parent_expiry = time.time() + 1000
    extended_expiry = time.time() + 2000  # Child outlasts parent!

    witness = ZKDelegationWitness(
        parent_capability_secret=12345,
        parent_permission_mask=0b1111,
        parent_expiry=parent_expiry,
        delegation_nonce=67890,
        delegatee_did="did:walmerklx:subagent",
        delegatee_permission_mask=0b0001,
        expiry_timestamp=extended_expiry,
    )

    with pytest.raises(ZKDelegationError, match="Temporal violation"):
        ZKDelegationProver.generate_proof(witness)


def test_zk_verifier_rejection_tampered_delegatee():
    """Verifier must reject proof if adversary tampers with delegatee in public signal."""
    witness = ZKDelegationWitness(
        parent_capability_secret=1234567,
        parent_permission_mask=0b11,
        parent_expiry=time.time() + 3600,
        delegation_nonce=891011,
        delegatee_did="did:walmerklx:legitimate_delegatee",
        delegatee_permission_mask=0b01,
        expiry_timestamp=time.time() + 1800,
    )

    proof = ZKDelegationProver.generate_proof(witness)

    # Adversary alters delegatee DID
    proof.delegatee_did = "did:walmerklx:attacker"
    # Verifier MUST reject because delegatee_did != expected or hash mismatch
    assert ZKDelegationVerifier.verify_proof(proof) is False


def test_zk_verifier_rejection_tampered_permission_mask():
    """Verifier must reject proof if adversary modifies the permission mask in public signals."""
    witness = ZKDelegationWitness(
        parent_capability_secret=1234567,
        parent_permission_mask=0b1111,
        parent_expiry=time.time() + 3600,
        delegation_nonce=891011,
        delegatee_did="did:walmerklx:legitimate_delegatee",
        delegatee_permission_mask=0b0001,  # child only granted read
        expiry_timestamp=time.time() + 1800,
    )

    proof = ZKDelegationProver.generate_proof(witness)

    # Adversary inflates permission mask
    proof.delegatee_permission_mask = 0b1111
    assert ZKDelegationVerifier.verify_proof(proof) is False


def test_zk_verifier_rejection_corrupted_response_scalar():
    """Verifier must mathematically reject forged/corrupted Schnorr response scalars."""
    witness = ZKDelegationWitness(
        parent_capability_secret=9999999,
        parent_permission_mask=0b101,
        parent_expiry=time.time() + 3600,
        delegation_nonce=8888888,
        delegatee_did="did:walmerklx:delegatee",
        delegatee_permission_mask=0b001,
        expiry_timestamp=time.time() + 1800,
    )

    proof = ZKDelegationProver.generate_proof(witness)

    # Corrupt response scalar s_secret
    bad_scalar = (int(proof.response_secret, 16) + 1) % BN254_FIELD_ORDER
    proof.response_secret = hex(bad_scalar)
    assert ZKDelegationVerifier.verify_proof(proof) is False


def test_end_to_end_zk_delegation_pipeline(delegation_mgr, capability_mgr):
    """End-to-end integration test: Issue parent capability -> delegate via ZK -> verify ZK capability."""
    # 1. Issue root capability to parent
    root_cap = capability_mgr.issue_capability(
        subject_did="did:walmerklx:parent_agent",
        resource="database_cluster",
        action="read_write",
        scope={"actions": ["read", "write"], "database": "production_sql"},
        secrecy="CONFIDENTIAL",
        integrity="HIGH",
        ttl_seconds=3600,
    )

    # 2. Delegate capability to child agent with attenuated scope (read only) using ZK Proof
    attenuated_scope = {"actions": ["read"], "database": "production_sql"}
    zk_cap = delegation_mgr.delegate_with_zk(
        parent_signed_cap=root_cap,
        new_subject_did="did:walmerklx:child_agent",
        restricted_scope=attenuated_scope,
        ttl_seconds=1800,
    )

    assert isinstance(zk_cap, ZKDelegatedCapability)
    assert zk_cap.signed_capability.capability.subject_did == "did:walmerklx:child_agent"
    assert zk_cap.zk_proof.delegatee_did == "did:walmerklx:child_agent"

    # 3. Direct verification of ZKDelegatedCapability
    assert delegation_mgr.verify_zk_delegation(zk_cap) is True

    # 4. Anti-Replay Gate: Verifying the same token a second time must be rejected
    assert delegation_mgr.verify_zk_delegation(zk_cap) is False

    # 5. JSON serialization / deserialization round-trip verification on fresh delegation
    zk_cap2 = delegation_mgr.delegate_with_zk(
        parent_signed_cap=root_cap,
        new_subject_did="did:walmerklx:child_agent_2",
        restricted_scope=attenuated_scope,
        ttl_seconds=1800,
    )
    json_repr2 = zk_cap2.to_json()
    assert isinstance(json_repr2, str)
    assert delegation_mgr.verify_zk_delegation(json_repr2) is True

    # 6. Tuple unpacking backward compatibility check
    unpacked_signed, unpacked_proof = zk_cap
    assert isinstance(unpacked_signed, SignedCapability)
    assert isinstance(unpacked_proof, ZKDelegationProof)
    assert unpacked_signed.capability.subject_did == "did:walmerklx:child_agent"
    assert unpacked_proof.delegatee_did == "did:walmerklx:child_agent"


def test_end_to_end_zk_delegation_rejection_on_expired_token(delegation_mgr, capability_mgr):
    """Verifier must reject token that has expired."""
    root_cap = capability_mgr.issue_capability(
        subject_did="did:walmerklx:parent_agent",
        resource="database_cluster",
        action="read",
        scope={"actions": ["read"]},
        secrecy="CONFIDENTIAL",
        integrity="HIGH",
        ttl_seconds=10,
    )

    zk_cap = delegation_mgr.delegate_with_zk(
        parent_signed_cap=root_cap,
        new_subject_did="did:walmerklx:child_agent",
        restricted_scope={"actions": ["read"]},
        ttl_seconds=1,
    )

    time.sleep(1.2)
    # Verification must return False or fail because time has expired
    assert delegation_mgr.verify_zk_delegation(zk_cap) is False
