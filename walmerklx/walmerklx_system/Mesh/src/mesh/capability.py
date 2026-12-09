import time
import uuid
import json
import logging
from typing import List, Dict, Optional, Set
from pydantic import BaseModel
from .identity import IdentityManager, PeerRegistry, record_nonce

from .fast_revocation import FastRevocationIndex

logger = logging.getLogger(__name__)


class Capability(BaseModel):
    issuer_did: str
    subject_did: str
    resource: str
    action: str
    scope: dict
    secrecy: str
    integrity: str
    issued_at: float
    expires_at: float
    nonce: str
    delegation_chain: List[str]  # Hashes of parent capability signatures


class SignedCapability(BaseModel):
    capability: Capability
    signature_hex: str
    issuer_cert_pem: str


class CapabilityVerificationError(Exception):
    """Raised with a reason when a capability fails verification."""
    pass


class CapabilityManager:
    """
    Manages Zero-Trust Capability Issuance and Verification using
    Cryptographically Signed Capability Delegation (RSA-PSS / SHA-256)
    accelerated with an O(1) in-memory Bloom filter for instant revocation verification.

    Security properties:
      - Unforgeability: capabilities are RSA-PSS signed by a CA-verified identity.
      - Expiry enforcement: expired capabilities are hard-denied.
      - Revocation: explicit revocation via signature hash & Bloom filter.
      - Replay protection: each nonce is recorded on first use; reuse is denied.
      - Scope non-escalation: enforced during delegation in delegate().
    """

    def __init__(self, identity: IdentityManager, registry: PeerRegistry, db_path: Optional[str] = None):
        self.identity = identity
        self.registry = registry

        import os
        self.db_path = db_path or os.path.join(os.path.dirname(__file__), "..", "..", "..", "walmerklx_decisions.db")
        self._init_db()
        self.fast_revocation = FastRevocationIndex(db_path=self.db_path)

    def _init_db(self):
        import sqlite3
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS revoked_capabilities (
                    signature_hex TEXT PRIMARY KEY,
                    revoked_at REAL NOT NULL
                )
            """)
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"[CapabilityManager] Failed to initialize DB: {e}")

    def _is_revoked(self, signature_hex: str) -> bool:
        return self.fast_revocation.is_revoked(signature_hex)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def issue_capability(
        self,
        subject_did: str,
        resource: str,
        action: str,
        scope: dict,
        secrecy: str,
        integrity: str,
        ttl_seconds: float,
        previous_chain: Optional[List[str]] = None,
    ) -> SignedCapability:
        """
        Issues a new signed capability bound to subject_did, resource, and action.

        Args:
            subject_did:     The DID of the agent receiving the capability.
            resource:        The resource this capability grants access to.
            action:          The permitted action on the resource.
            scope:           Fine-grained scope dictionary.
            secrecy:         DIFC secrecy label (e.g. CONFIDENTIAL, PUBLIC).
            integrity:       DIFC integrity label (e.g. HIGH, MEDIUM).
            ttl_seconds:     Time-to-live in seconds from now.
            previous_chain:  SHA-256 hashes of parent capability signatures for delegation.

        Returns:
            A SignedCapability containing the capability and RSA-PSS signature.
        """
        cap = Capability(
            issuer_did=self.identity.did,
            subject_did=subject_did,
            resource=resource,
            action=action,
            scope=scope,
            secrecy=secrecy,
            integrity=integrity,
            issued_at=time.time(),
            expires_at=time.time() + ttl_seconds,
            nonce=uuid.uuid4().hex,
            delegation_chain=previous_chain or [],
        )

        sig = self.identity.sign_payload(cap.model_dump())
        signed = SignedCapability(
            capability=cap,
            signature_hex=sig,
            issuer_cert_pem=self.identity.cert_pem,
        )
        logger.info(
            f"[Capability] Issued capability for subject={subject_did} "
            f"resource={resource} action={action} nonce={cap.nonce}"
        )
        return signed

    def verify_capability(self, signed_cap: SignedCapability) -> bool:
        """
        Full verification pipeline. Returns True only if ALL checks pass.

        Checks (in order):
          1. Expiry
          2. Revocation
          3. Replay (nonce uniqueness)
          4. Issuer trust (CA cert validation)
          5. Cryptographic signature integrity
        """
        cap = signed_cap.capability
        sig_hex = signed_cap.signature_hex

        # 1. Expiry
        if time.time() > cap.expires_at:
            logger.warning(f"[Capability] DENY – expired (nonce={cap.nonce})")
            return False

        # 2. Revocation (both signature hex and agent block)
        if self._is_revoked(sig_hex) or self.is_agent_blocked(cap.subject_did):
            logger.warning(f"[Capability] DENY – revoked capability or blocked agent (nonce={cap.nonce})")
            return False

        # 3. Replay protection — record_nonce returns False if already seen
        if not record_nonce(cap.nonce, cap.expires_at):
            logger.warning(f"[Capability] DENY – replayed nonce (nonce={cap.nonce})")
            return False

        # 4. Issuer trust
        if not self.registry.is_trusted(signed_cap.issuer_cert_pem):
            logger.warning(f"[Capability] DENY – untrusted issuer cert (nonce={cap.nonce})")
            return False

        # 5. Cryptographic signature
        is_valid = self.identity.verify_signature(
            cert_pem=signed_cap.issuer_cert_pem,
            payload=cap.model_dump(),
            signature_hex=sig_hex,
        )
        if not is_valid:
            logger.warning(f"[Capability] DENY – invalid signature (nonce={cap.nonce})")
            return False

        logger.info(f"[Capability] ALLOW – verified (subject={cap.subject_did} nonce={cap.nonce})")
        return True

    def expire(self, signed_cap: SignedCapability) -> None:
        """
        Explicitly marks a capability as expired by revoking it.
        This is equivalent to an early revocation. The capability's signature
        is added to the revocation list.
        """
        self.revoke(signed_cap)
        logger.info(f"[Capability] Expired capability (nonce={signed_cap.capability.nonce})")

    def revoke(self, signed_cap: SignedCapability) -> None:
        """
        Adds a capability's signature to the revocation list database.
        Any subsequent verification of this capability will be denied.
        """
        import sqlite3
        sig_hex = signed_cap.signature_hex
        self.fast_revocation.add_revocation(sig_hex)
        logger.info(f"[Capability] Revoked capability (nonce={signed_cap.capability.nonce})")

    def revoke_agent(self, agent_id: str) -> None:
        """
        Adds an agent revocation marker to the database and Bloom index.
        All capabilities issued to this agent (subject_did) will be rejected.
        """
        self.fast_revocation.add_revocation(f"agent_block:{agent_id}")
        logger.info(f"[Capability] Revoked all capabilities for agent {agent_id} in DB and Bloom index")

    block_agent = revoke_agent

    def is_agent_blocked(self, agent_id: str) -> bool:
        """Checks if the agent has a block/revocation marker in the fast index or database."""
        return self.fast_revocation.is_revoked(f"agent_block:{agent_id}")

    def delegate(
        self,
        parent_signed_cap: SignedCapability,
        new_subject_did: str,
        restricted_scope: dict,
        ttl_seconds: float,
    ) -> SignedCapability:
        """
        Creates a delegated capability from a parent capability.

        Scope restrictions are enforced: the delegate cannot claim scopes
        that the parent does not possess. Expiry is bounded by the parent's
        expires_at.

        This uses Cryptographic Capability Delegation (RSA-PSS chained
        signatures), NOT zk-SNARKs.

        Args:
            parent_signed_cap: The signed parent capability.
            new_subject_did:   The DID of the delegate agent.
            restricted_scope:  Scope for the delegate; must be a subset of parent scope.
            ttl_seconds:       Requested TTL; bounded by parent's expires_at.

        Returns:
            A new SignedCapability for the delegate.

        Raises:
            CapabilityVerificationError: If the parent is invalid or scope escalation is attempted.
        """
        # Verify the parent capability (skip replay check for delegation — use raw check)
        parent_cap = parent_signed_cap.capability
        if time.time() > parent_cap.expires_at:
            raise CapabilityVerificationError("Parent capability is expired.")
        if self._is_revoked(parent_signed_cap.signature_hex):
            raise CapabilityVerificationError("Parent capability is revoked.")
        if not self.registry.is_trusted(parent_signed_cap.issuer_cert_pem):
            raise CapabilityVerificationError("Parent capability has untrusted issuer.")
        if not self.identity.verify_signature(
            cert_pem=parent_signed_cap.issuer_cert_pem,
            payload=parent_cap.model_dump(),
            signature_hex=parent_signed_cap.signature_hex,
        ):
            raise CapabilityVerificationError("Parent capability has invalid signature.")

        # Scope non-escalation check
        parent_scope = parent_cap.scope
        for k, v in restricted_scope.items():
            if k not in parent_scope:
                raise CapabilityVerificationError(
                    f"Scope escalation denied: key '{k}' not in parent scope."
                )
            if isinstance(parent_scope[k], list) and isinstance(v, list):
                if not set(v).issubset(set(parent_scope[k])):
                    raise CapabilityVerificationError(
                        f"Scope escalation denied: value {v} exceeds parent {parent_scope[k]}."
                    )

        # Bound expiry to parent
        actual_expiry = min(parent_cap.expires_at, time.time() + ttl_seconds)
        actual_ttl = actual_expiry - time.time()

        # Build delegation chain: append SHA-256 of parent signature
        parent_sig_hash = _sha256_hex(parent_signed_cap.signature_hex)
        new_chain = parent_cap.delegation_chain.copy()
        new_chain.append(parent_sig_hash)

        return self.issue_capability(
            subject_did=new_subject_did,
            resource=parent_cap.resource,
            action=parent_cap.action,
            scope=restricted_scope,
            secrecy=parent_cap.secrecy,
            integrity=parent_cap.integrity,
            ttl_seconds=actual_ttl,
            previous_chain=new_chain,
        )


def _sha256_hex(value: str) -> str:
    import hashlib
    return hashlib.sha256(value.encode("utf-8")).hexdigest()
