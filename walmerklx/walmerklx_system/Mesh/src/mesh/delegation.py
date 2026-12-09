"""
Walmerklx Delegation Manager with Production Zero-Knowledge Proofs.
===================================================================

Combines Cryptographic Capability Delegation using RSA-PSS chained signatures
with real Zero-Knowledge Proofs (NIZKPoK over BN254 Poseidon commitments).

Security guarantees:
  1. Scope non-escalation: delegatee cannot claim permissions the parent does not possess.
     Enforced both in Python and in the cryptographic ZK circuit constraints.
  2. Expiry bounding: delegatee TTL is strictly bounded by the parent's expires_at.
  3. Identity Binding: Proof is cryptographically tied to the delegatee DID.
  4. Dual Verification: Verifies both standard PKI chain and Zero-Knowledge proofs.
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple, Union

from .capability import CapabilityManager, SignedCapability
from .zk_delegation import (
    ZKDelegationError,
    ZKDelegationProof,
    ZKDelegationProver,
    ZKDelegationVerifier,
    ZKDelegationWitness,
    string_to_field_element,
)

logger = logging.getLogger(__name__)


@dataclass
class ZKDelegatedCapability:
    """Combines an RSA-PSS signed capability with an elliptic curve NIZKPoK zero-knowledge proof."""
    signed_capability: SignedCapability
    zk_proof: ZKDelegationProof

    def __iter__(self):
        yield self.signed_capability
        yield self.zk_proof

    def to_json(self) -> str:
        return json.dumps({
            "signed_capability": self.signed_capability.model_dump(),
            "zk_proof": self.zk_proof.to_dict()
        })

    @classmethod
    def from_json(cls, json_str: str) -> ZKDelegatedCapability:
        data = json.loads(json_str)
        return cls(
            signed_capability=SignedCapability(**data["signed_capability"]),
            zk_proof=ZKDelegationProof.from_dict(data["zk_proof"])
        )


class DelegationException(Exception):
    """Raised when a delegation attempt fails security checks."""
    pass


def _scope_to_permission_mask(scope: dict) -> int:
    """
    Encodes standard scope keys/actions into a 16-bit permission integer bitmask.
    bit 0: read
    bit 1: write
    bit 2: execute
    bit 3: admin
    bit 4: query
    bit 5: transfer
    bit 6: mutate
    """
    mask = 0
    actions = scope.get("actions") or []
    if isinstance(actions, str):
        actions = [actions]

    action_map = {
        "read": 1 << 0,
        "read_secret": 1 << 0,
        "write": 1 << 1,
        "execute": 1 << 2,
        "admin": 1 << 3,
        "query": 1 << 4,
        "transfer": 1 << 5,
        "mutate": 1 << 6,
    }

    for a in actions:
        mask |= action_map.get(str(a).lower(), 1 << 7)

    # If explicit permission_mask in scope, fold it in
    if "permission_mask" in scope and isinstance(scope["permission_mask"], int):
        mask |= scope["permission_mask"]

    return mask or 0x0001


class DelegationManager:
    """
    Manages Cryptographic Capability Delegation chains with Zero-Knowledge verification.
    """

    def __init__(self, capability_manager: CapabilityManager, circuit_dir: str = "circuits"):
        self.capability_manager = capability_manager
        self.circuit_dir = circuit_dir

    def delegate_capability(
        self,
        parent_signed_cap: SignedCapability,
        new_subject_did: str,
        restricted_scope: dict,
        ttl_seconds: float,
    ) -> SignedCapability:
        """
        Creates a delegated capability from a valid parent capability (RSA-PSS chained).
        """
        try:
            delegated = self.capability_manager.delegate(
                parent_signed_cap=parent_signed_cap,
                new_subject_did=new_subject_did,
                restricted_scope=restricted_scope,
                ttl_seconds=ttl_seconds,
            )
            logger.info(
                f"[Delegation] Delegated capability: "
                f"parent_subject={parent_signed_cap.capability.subject_did} "
                f"→ new_subject={new_subject_did} "
                f"resource={delegated.capability.resource} "
                f"chain_depth={len(delegated.capability.delegation_chain)}"
            )
            return delegated
        except Exception as e:
            raise DelegationException(f"Delegation failed: {e}") from e

    def delegate_with_zk(
        self,
        parent_signed_cap: Union[SignedCapability, str, dict],
        new_subject_did: str,
        restricted_scope: dict,
        ttl_seconds: float,
        parent_secret: Optional[int] = None,
    ) -> ZKDelegatedCapability:
        """
        Creates a delegated capability accompanied by a cryptographic Zero-Knowledge Proof.

        The proof demonstrates knowledge of the parent capability secret and authorization
        nonce without revealing either to the verifier, enforcing scope attenuation and
        expiration bounding over the BN254 scalar field.
        """
        try:
            # 0. Coerce parent_signed_cap to SignedCapability if provided as str or dict
            if isinstance(parent_signed_cap, str):
                try:
                    data = json.loads(parent_signed_cap)
                    parent_signed_cap = SignedCapability(**data)
                except Exception as parse_err:
                    raise DelegationException(f"Invalid parent capability JSON: {parse_err}") from parse_err
            elif isinstance(parent_signed_cap, dict):
                parent_signed_cap = SignedCapability(**parent_signed_cap)

            # 1. Standard capability delegation
            delegated = self.delegate_capability(
                parent_signed_cap=parent_signed_cap,
                new_subject_did=new_subject_did,
                restricted_scope=restricted_scope,
                ttl_seconds=ttl_seconds,
            )

            # 2. Derive parent secret if not explicitly provided
            if parent_secret is None:
                parent_sig_bytes = bytes.fromhex(parent_signed_cap.signature_hex)
                parent_secret = int.from_bytes(parent_sig_bytes[:32], "big")

            # 3. Derive permission masks
            parent_mask = _scope_to_permission_mask(parent_signed_cap.capability.scope)
            delegatee_mask = _scope_to_permission_mask(restricted_scope)

            # 4. Generate random nonce
            import secrets
            nonce = secrets.randbelow(1 << 128)

            # 5. Build Witness
            witness = ZKDelegationWitness(
                parent_capability_secret=parent_secret,
                parent_permission_mask=parent_mask,
                parent_expiry=parent_signed_cap.capability.expires_at,
                delegation_nonce=nonce,
                delegatee_did=new_subject_did,
                delegatee_permission_mask=delegatee_mask,
                expiry_timestamp=delegated.capability.expires_at,
            )

            # 6. Synthesize Zero-Knowledge Proof
            proof = ZKDelegationProver.generate_proof(witness)

            logger.info(
                f"[DelegationZK] Successfully synthesized ZK proof for {new_subject_did} "
                f"(Commitment: {proof.public_delegation_commitment[:16]}...)"
            )
            return ZKDelegatedCapability(signed_capability=delegated, zk_proof=proof)

        except ZKDelegationError as zk_err:
            raise DelegationException(f"Zero-Knowledge Delegation failed constraint check: {zk_err}") from zk_err
        except Exception as e:
            raise DelegationException(f"Zero-Knowledge Delegation error: {e}") from e

    def verify_delegation_chain(self, signed_cap: SignedCapability) -> bool:
        """
        Verifies that the full standard delegation chain is valid using capability manager.
        """
        return self.capability_manager.verify_capability(signed_cap)

    def verify_zk_delegation(
        self,
        signed_cap: Union[SignedCapability, ZKDelegatedCapability, str, dict],
        zk_proof: Optional[ZKDelegationProof] = None,
        expected_permission_mask: Optional[int] = None,
    ) -> bool:
        """
        Dual verification:
          1. Verifies standard capability PKI chain, signature, expiry, and revocation.
          2. Verifies cryptographic Zero-Knowledge proof over BN254.

        Returns True ONLY if BOTH verification steps succeed.
        """
        # Unpack if ZKDelegatedCapability or JSON string
        if isinstance(signed_cap, ZKDelegatedCapability):
            zk_proof = signed_cap.zk_proof
            signed_cap = signed_cap.signed_capability
        elif isinstance(signed_cap, str):
            try:
                zk_cap = ZKDelegatedCapability.from_json(signed_cap)
                zk_proof = zk_cap.zk_proof
                signed_cap = zk_cap.signed_capability
            except Exception:
                # Try parsing as standard SignedCapability
                signed_cap = SignedCapability(**json.loads(signed_cap))
        elif isinstance(signed_cap, dict):
            if "signed_capability" in signed_cap and "zk_proof" in signed_cap:
                zk_proof = ZKDelegationProof.from_dict(signed_cap["zk_proof"])
                signed_cap = SignedCapability(**signed_cap["signed_capability"])
            else:
                signed_cap = SignedCapability(**signed_cap)

        if zk_proof is None:
            logger.warning("[DelegationZK] DENY – Missing Zero-Knowledge proof object.")
            return False

        # Step 1: Standard capability verification
        if not self.verify_delegation_chain(signed_cap):
            logger.warning("[DelegationZK] DENY – Base capability verification failed.")
            return False

        # Step 2: Zero-Knowledge proof verification
        zk_valid = ZKDelegationVerifier.verify_proof(
            proof=zk_proof,
            expected_did=signed_cap.capability.subject_did,
            expected_permission_mask=expected_permission_mask,
        )

        if not zk_valid:
            logger.warning("[DelegationZK] DENY – Zero-Knowledge proof verification failed.")
            return False

        logger.info(
            f"[DelegationZK] ALLOW – Dual capability & ZK proof verified successfully for "
            f"{signed_cap.capability.subject_did}"
        )
        return True

    def get_chain_depth(self, signed_cap: SignedCapability) -> int:
        """Returns the number of delegation hops."""
        return len(signed_cap.capability.delegation_chain)
