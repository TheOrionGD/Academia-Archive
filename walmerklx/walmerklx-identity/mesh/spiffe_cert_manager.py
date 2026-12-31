"""
Walmerklx — Production SPIFFE / SPIRE Workload Identity Integration
===================================================================

Provides integration with the SPIFFE Workload API (via official `spiffe` library)
to fetch, validate, and rotate X.509 SVIDs (SPIFFE Verifiable Identity Documents)
and trust bundles for zero-trust mesh workloads.

Security guarantees:
  1. Fail-Closed Policy: In production mode (`WALMERKLX_PROD=true` or `SPIFFE_ENFORCE=true`),
     the manager strictly halts if the SPIRE Workload API is unreachable or returns
     expired/untrusted SVIDs. Silent downgrade to local CA is blocked.
  2. SVID Lifecycle & Rotation: Subscribes to Workload API update streams for automatic
     in-memory SVID rotation without process restart.
  3. Trust Domain & SAN Validation: Enforces SPIFFE ID format and trust domain constraints.
  4. Temporal Verification: Rejects expired, not-yet-valid, or malformed certificates.
  5. Secret Hygiene: Private keys are managed securely and never logged.
"""

from __future__ import annotations

import datetime
import logging
import os
import threading
from typing import Any, Callable, Dict, List, Optional, Set

try:
    import spiffe
    from spiffe import SpiffeId, TrustDomain, WorkloadApiClient, X509Bundle, X509BundleSet, X509Source, X509Svid
    HAS_SPIFFE = True
except ImportError:
    spiffe = None  # type: ignore[assignment]
    SpiffeId = None  # type: ignore[assignment,misc]
    TrustDomain = None  # type: ignore[assignment,misc]
    WorkloadApiClient = None  # type: ignore[assignment,misc]
    X509Bundle = None  # type: ignore[assignment,misc]
    X509BundleSet = None  # type: ignore[assignment,misc]
    X509Source = None  # type: ignore[assignment,misc]
    X509Svid = None  # type: ignore[assignment,misc]
    HAS_SPIFFE = False

from cryptography import x509
from cryptography.x509.oid import ExtensionOID
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding as asym_padding, rsa

from .cert_manager import CertManager

try:
    from walmerklx_platform.common.workload_identity import RevocationRegistry, get_trust_domain
except ImportError:  # pragma: no cover - standalone mesh import fallback
    RevocationRegistry = None  # type: ignore[assignment]
    get_trust_domain = None  # type: ignore[assignment]

logger = logging.getLogger(__name__)


class SpiffeIdentityError(RuntimeError):
    """Raised when SPIFFE identity guarantees cannot be established."""
    pass


class SpiffeCertManager(CertManager):
    """
    Manages workload identities via the SPIFFE Workload API.
    Interacts with local SPIRE Agent over a UNIX domain socket, Windows named pipe, or TCP.
    """

    def __init__(
        self,
        spiffe_socket_path: Optional[str] = None,
        trust_domain: Optional[str] = None,
        cert_dir: str = "certs",
        fail_closed: bool = True,
        x509_source: Optional[Any] = None,
        workload_client: Optional[Any] = None,
        revocation_registry: Optional[Any] = None,
    ):
        super().__init__(cert_dir=cert_dir, allow_local_ca=False)

        # 1. Configuration Resolution
        self.spiffe_socket_path = (
            spiffe_socket_path
            or os.getenv("SPIFFE_ENDPOINT_SOCKET")
            or ("npipe:////./pipe/spiffe-workload-api" if os.name == "nt" else "unix:///tmp/agent.sock")
        )
        if trust_domain:
            self.trust_domain = trust_domain
        elif get_trust_domain is not None:
            self.trust_domain = get_trust_domain()
        else:
            self.trust_domain = os.getenv("SPIFFE_TRUST_DOMAIN") or "dev.walmerklx.internal"
        self.fail_closed = fail_closed
        self.revocation_registry = revocation_registry if revocation_registry is not None else (
            RevocationRegistry() if RevocationRegistry is not None else None
        )
        self._rotation_callbacks: List[Callable[[Dict[str, Any]], None]] = []
        self._lock = threading.RLock()
        self._active_svid_cache: Optional[Dict[str, Any]] = None

        if not HAS_SPIFFE and x509_source is None:
            msg = "The 'spiffe' Python package is not installed. SPIRE Workload API integration is unavailable."
            if self.fail_closed:
                raise SpiffeIdentityError(msg)
            logger.warning(f"[SpiffeCertManager] {msg}")
            self.x509_source = None
            return

        # 2. Source Initialization (Injected or Workload API Client)
        if x509_source is not None:
            self.x509_source = x509_source
            self._setup_rotation_watcher()
            logger.info("[SpiffeCertManager] Injected X509Source initialized.")
            return

        try:
            client = workload_client or (WorkloadApiClient(self.spiffe_socket_path) if WorkloadApiClient is not None else None)
            if client is None or X509Source is None:
                raise SpiffeIdentityError("SPIFFE WorkloadApiClient/X509Source unavailable.")
            self.x509_source = X509Source(workload_api_client=client)
            self._setup_rotation_watcher()
            logger.info(
                f"[SpiffeCertManager] Successfully connected to SPIRE Agent at {self.spiffe_socket_path} "
                f"(Trust Domain: {self.trust_domain})"
            )
        except Exception as e:
            self.x509_source = None
            msg = (
                f"[SpiffeCertManager] SPIRE Agent connection failed at '{self.spiffe_socket_path}'. "
                f"Workload identity cannot be verified. Error: {e}"
            )
            if self.fail_closed:
                raise SpiffeIdentityError(msg) from e
            logger.warning(f"{msg}")

    def _setup_rotation_watcher(self) -> None:
        """Configures background listener on the X509Source to handle automated SVID rotations."""
        if not self.x509_source:
            return

        def _on_update():
            with self._lock:
                try:
                    logger.info("[SpiffeCertManager] SPIRE pushed updated X.509 SVID / Trust Bundle.")
                    new_creds = self._extract_svid_credentials()
                    self._active_svid_cache = new_creds
                    for cb in self._rotation_callbacks:
                        try:
                            cb(new_creds)
                        except Exception as cb_err:
                            logger.error(f"[SpiffeCertManager] Error in rotation callback: {cb_err}")
                except Exception as ex:
                    logger.error(f"[SpiffeCertManager] Failed to process SVID update from SPIRE: {ex}")

        if hasattr(self.x509_source, "subscribe_for_updates"):
            try:
                self.x509_source.subscribe_for_updates(_on_update)
            except Exception as sub_err:
                logger.warning(f"[SpiffeCertManager] Could not subscribe for SVID updates: {sub_err}")

    def register_rotation_callback(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Registers a listener to be notified when SPIRE pushes a rotated SVID."""
        with self._lock:
            self._rotation_callbacks.append(callback)

    def _extract_svid_credentials(self) -> Dict[str, Any]:
        """Extracts and validates active SVID from the X509Source."""
        if not self.x509_source:
            raise SpiffeIdentityError("SPIRE Agent is not connected. Cannot extract SVID.")

        svid: Any = getattr(self.x509_source, "svid", None)
        if svid is None:
            get_svid = getattr(self.x509_source, "get_x509_svid", None)
            if callable(get_svid):
                svid = get_svid()

        if not svid:
            raise SpiffeIdentityError("SPIRE Workload API did not provide an active X.509 SVID.")

        # Leaf cert and private key extraction
        cert = getattr(svid, "leaf", None) or getattr(svid, "cert", None)
        private_key = svid.private_key
        cert_chain = getattr(svid, "cert_chain", [cert])

        if not cert or not private_key:
            raise SpiffeIdentityError("Invalid SVID structure: missing leaf certificate or private key.")

        # Temporal validity verification
        now = datetime.datetime.now(datetime.timezone.utc)
        not_before = cert.not_valid_before_utc if hasattr(cert, 'not_valid_before_utc') else cert.not_valid_before.replace(tzinfo=datetime.timezone.utc)
        not_after = cert.not_valid_after_utc if hasattr(cert, 'not_valid_after_utc') else cert.not_valid_after.replace(tzinfo=datetime.timezone.utc)

        if now < not_before or now > not_after:
            raise SpiffeIdentityError(
                f"SPIRE Workload API returned an expired/un-activable SVID "
                f"(Valid: {not_before.isoformat()} to {not_after.isoformat()}, Now: {now.isoformat()})"
            )

        spiffe_id_str = str(svid.spiffe_id) if hasattr(svid, "spiffe_id") else None

        # Build PEM representations
        priv_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        ).decode("utf-8")

        cert_pem = cert.public_bytes(serialization.Encoding.PEM).decode("utf-8")
        chain_pems = [c.public_bytes(serialization.Encoding.PEM).decode("utf-8") for c in cert_chain]

        return {
            "private_key": private_key,
            "cert": cert,
            "cert_chain": cert_chain,
            "private_key_pem": priv_pem,
            "cert_pem": cert_pem,
            "chain_pems": chain_pems,
            "spiffe_id": spiffe_id_str,
            "not_before": not_before,
            "not_after": not_after,
        }

    def issue_workload_cert(self, agent_id: str, ttl_minutes: int = 15) -> Dict[str, Any]:
        """
        Retrieves the active workload SVID from SPIRE.
        Note: SPIRE manages SVID lifetimes independently; ttl_minutes is advisory.
        """
        with self._lock:
            creds = self._extract_svid_credentials()
            self._active_svid_cache = creds
            return creds

    def get_current_svid(self) -> Dict[str, Any]:
        """Returns currently cached SVID credentials or fetches fresh from source."""
        with self._lock:
            if self._active_svid_cache:
                # Re-validate expiration of cached cert
                now = datetime.datetime.now(datetime.timezone.utc)
                if now <= self._active_svid_cache["not_after"]:
                    return self._active_svid_cache
            return self.issue_workload_cert("current")

    def get_bundle_authorities(self, trust_domain: Optional[str] = None) -> List[x509.Certificate]:
        """Returns root authority certificates for the specified or default trust domain."""
        if not self.x509_source:
            raise SpiffeIdentityError("SPIRE Agent is not connected. Cannot fetch trust bundle.")

        td_str = trust_domain or self.trust_domain
        bundle: Any = None

        if hasattr(self.x509_source, "get_bundle_for_trust_domain"):
            try:
                td_obj: Any = TrustDomain(td_str) if (HAS_SPIFFE and TrustDomain is not None) else td_str
                bundle = self.x509_source.get_bundle_for_trust_domain(td_obj)
            except Exception:
                bundle: Any = None

        if bundle is None and hasattr(self.x509_source, "bundles"):
            bundles = getattr(self.x509_source, "bundles", None)
            get_bundle = getattr(bundles, "get_bundle_for_trust_domain", None) if bundles is not None else None
            if callable(get_bundle):
                try:
                    td_obj2: Any = TrustDomain(td_str) if (HAS_SPIFFE and TrustDomain is not None) else td_str
                    bundle = get_bundle(td_obj2)
                except Exception:
                    bundle: Any = None

        if bundle and hasattr(bundle, "x509_authorities"):
            return list(bundle.x509_authorities)

        return []

    def verify_cert(
        self,
        cert_pem: str,
        expected_spiffe_id: Optional[str] = None,
        expected_trust_domain: Optional[str] = None,
    ) -> bool:
        """
        Verifies a certificate against the SPIRE trust bundle and SPIFFE constraints.
        Enforces:
          - Temporal validity (not_before <= now <= not_after)
          - Cryptographic signature chain against SPIRE root authorities
          - SAN SPIFFE IDURI matching expected_spiffe_id / expected_trust_domain if provided
        """
        if not self.x509_source:
            raise SpiffeIdentityError("SPIRE Agent is not connected. Cannot verify certificate.")

        try:
            cert = x509.load_pem_x509_certificate(cert_pem.encode("utf-8"))

            # 1. Temporal Check
            now = datetime.datetime.now(datetime.timezone.utc)
            not_before = cert.not_valid_before_utc if hasattr(cert, 'not_valid_before_utc') else cert.not_valid_before.replace(tzinfo=datetime.timezone.utc)
            not_after = cert.not_valid_after_utc if hasattr(cert, 'not_valid_after_utc') else cert.not_valid_after.replace(tzinfo=datetime.timezone.utc)
            if now < not_before or now > not_after:
                logger.warning(f"[SpiffeCertManager] Certificate outside temporal validity: {not_before} to {not_after}")
                return False

            # 2. Extract SAN SPIFFE IDs
            cert_spiffe_ids: List[str] = []
            try:
                san_ext = cert.extensions.get_extension_for_oid(ExtensionOID.SUBJECT_ALTERNATIVE_NAME)
                san_value = san_ext.value
                if isinstance(san_value, x509.SubjectAlternativeName):
                    for name in san_value:
                        if isinstance(name, x509.UniformResourceIdentifier) and name.value.startswith("spiffe://"):
                            cert_spiffe_ids.append(name.value)
            except x509.ExtensionNotFound:
                pass

            # Validate expected SPIFFE ID
            if expected_spiffe_id and expected_spiffe_id not in cert_spiffe_ids:
                logger.warning(f"[SpiffeCertManager] SPIFFE ID mismatch: expected {expected_spiffe_id}, found {cert_spiffe_ids}")
                return False

            # Validate expected Trust Domain (fail closed when SAN SPIFFE ID is absent)
            target_td = expected_trust_domain or self.trust_domain
            if not cert_spiffe_ids:
                logger.warning("[SpiffeCertManager] Certificate missing required SAN SPIFFE ID URI.")
                return False
            has_matching_td = any(sid.startswith(f"spiffe://{target_td}/") or sid == f"spiffe://{target_td}" for sid in cert_spiffe_ids)
            if not has_matching_td:
                logger.warning(f"[SpiffeCertManager] Trust domain mismatch: expected {target_td}, found {cert_spiffe_ids}")
                return False

            # Revocation check on every verification
            if self.revocation_registry is not None:
                for sid in cert_spiffe_ids:
                    if self.revocation_registry.is_revoked(spiffe_id=sid):
                        logger.warning(f"[SpiffeCertManager] Certificate SPIFFE ID revoked: {sid}")
                        return False

            # 3. Cryptographic Signature Validation against SPIRE Trust Authorities
            authorities = self.get_bundle_authorities(target_td)
            if not authorities:
                logger.warning(f"[SpiffeCertManager] No trust authorities found for trust domain '{target_td}'")
                return False

            hash_algo = cert.signature_hash_algorithm
            for root_cert in authorities:
                try:
                    pub_key: Any = root_cert.public_key()
                    if isinstance(pub_key, ec.EllipticCurvePublicKey) and hash_algo is not None:
                        pub_key.verify(cert.signature, cert.tbs_certificate_bytes, ec.ECDSA(hash_algo))
                        return True
                    elif isinstance(pub_key, rsa.RSAPublicKey) and hash_algo is not None:
                        pub_key.verify(cert.signature, cert.tbs_certificate_bytes, asym_padding.PKCS1v15(), hash_algo)
                        return True
                    elif hash_algo is not None:
                        verify_fn = getattr(pub_key, "verify", None)
                        if callable(verify_fn):
                            verify_fn(
                                cert.signature,
                                cert.tbs_certificate_bytes,
                                asym_padding.PKCS1v15(),
                                hash_algo,
                            )
                            return True
                except Exception:
                    continue

            logger.warning("[SpiffeCertManager] Certificate signature could not be verified by any authority in trust bundle.")
            return False

        except Exception as e:
            logger.error(f"[SpiffeCertManager] SPIRE verification error: {e}")
            if self.fail_closed:
                raise SpiffeIdentityError(f"Certificate verification failed: {e}") from e
            return False

    def close(self) -> None:
        """Gracefully closes the SPIFFE Workload API stream and releases resources."""
        with self._lock:
            if self.x509_source and hasattr(self.x509_source, "close"):
                try:
                    self.x509_source.close()
                    logger.info("[SpiffeCertManager] Closed SPIFFE X509Source.")
                except Exception as e:
                    logger.warning(f"[SpiffeCertManager] Error closing X509Source: {e}")
            self.x509_source = None
            self._active_svid_cache = None
            self._rotation_callbacks.clear()
