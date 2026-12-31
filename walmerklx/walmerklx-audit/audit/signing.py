"""Cryptographic batch signing using Ed25519 (with PEM key management)."""

from __future__ import annotations

import base64
import hashlib
import os
from dataclasses import dataclass
from typing import Any, Dict, Optional

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from .merkle import canonical_json_bytes


@dataclass(frozen=True)
class SignatureEnvelope:
    algorithm: str
    key_id: str
    signature_b64: str
    public_key_pem: str


class BatchSigner:
    """Interface for audit batch signing (local Ed25519, KMS/HSM adapter compatible)."""

    key_id: str
    algorithm: str

    def sign(self, manifest: Dict[str, Any]) -> SignatureEnvelope:
        raise NotImplementedError

    def verify(self, manifest: Dict[str, Any], signature_b64: str) -> bool:
        raise NotImplementedError

    def public_key_pem(self) -> str:
        raise NotImplementedError


class Ed25519BatchSigner(BatchSigner):
    """Production Ed25519 signer for audit batch manifests."""

    algorithm = "Ed25519"

    def __init__(
        self,
        private_key: Optional[Ed25519PrivateKey] = None,
        *,
        key_path: Optional[str] = None,
        key_id: Optional[str] = None,
    ) -> None:
        if private_key is not None:
            self._private_key = private_key
        elif key_path and os.path.exists(key_path):
            with open(key_path, "rb") as f:
                loaded = serialization.load_pem_private_key(f.read(), password=None)
            if not isinstance(loaded, Ed25519PrivateKey):
                raise ValueError(f"Key at {key_path} is not an Ed25519 private key.")
            self._private_key = loaded
        elif os.getenv("WALMERKLX_AUDIT_SIGNING_PRIVATE_KEY_PEM"):
            pem_bytes = os.environ["WALMERKLX_AUDIT_SIGNING_PRIVATE_KEY_PEM"].encode("utf-8")
            loaded = serialization.load_pem_private_key(pem_bytes, password=None)
            if not isinstance(loaded, Ed25519PrivateKey):
                raise ValueError("WALMERKLX_AUDIT_SIGNING_PRIVATE_KEY_PEM is not an Ed25519 private key.")
            self._private_key = loaded
        else:
            self._private_key = Ed25519PrivateKey.generate()
            if key_path:
                os.makedirs(os.path.dirname(os.path.abspath(key_path)), exist_ok=True)
                pem = self._private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption(),
                )
                with open(key_path, "wb") as f:
                    f.write(pem)
                try:
                    os.chmod(key_path, 0o600)
                except OSError:
                    pass

        self._public_key = self._private_key.public_key()
        pub_raw = self._public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        self.key_id = key_id or f"ed25519:{hashlib.sha256(pub_raw).hexdigest()[:16]}"

    def public_key_pem(self) -> str:
        return self._public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode("ascii")

    def sign(self, manifest: Dict[str, Any]) -> SignatureEnvelope:
        payload = canonical_json_bytes(manifest)
        sig = self._private_key.sign(payload)
        return SignatureEnvelope(
            algorithm=self.algorithm,
            key_id=self.key_id,
            signature_b64=base64.b64encode(sig).decode("ascii"),
            public_key_pem=self.public_key_pem(),
        )

    def verify(self, manifest: Dict[str, Any], signature_b64: str) -> bool:
        return verify_batch_signature(manifest, signature_b64, self.public_key_pem())


def verify_batch_signature(manifest: Dict[str, Any], signature_b64: str, public_key_pem: str) -> bool:
    """Verify an Ed25519 signature over a canonicalized batch manifest."""
    try:
        pub = serialization.load_pem_public_key(public_key_pem.encode("ascii"))
        if not isinstance(pub, Ed25519PublicKey):
            return False
        sig = base64.b64decode(signature_b64.encode("ascii"), validate=True)
        pub.verify(sig, canonical_json_bytes(manifest))
        return True
    except (InvalidSignature, ValueError, TypeError):
        return False
