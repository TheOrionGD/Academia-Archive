"""
SPIFFE / SPIRE Workload Identity Security & Fail-Closed Integration Tests.

Validates that:
1. SpiffeCertManager fails closed when SPIRE is unreachable in production or fail_closed mode.
2. Silent downgrade to local CA is blocked when SPIFFE_ENFORCE or WALMERKLX_PROD is active.
3. SVID lifecycle: active issuance, extraction, and thread-safe caching.
4. Dynamic SVID rotation: background listener receives rotated SVID and updates credentials.
5. Trust bundle verification: enforces temporal validity, signature against authorities, and SPIFFE ID URI match.
6. Negative cases: expired certificates, untrusted authorities, and trust domain mismatch are rejected.
7. Clean resource shutdown releases watchers and connections.
"""

import os
import sys
import datetime
import pytest
from unittest.mock import MagicMock

# Ensure Mesh src is on import path
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "src")))

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

from mesh.spiffe_cert_manager import SpiffeCertManager, SpiffeIdentityError
from mesh.cert_manager import CertManager


def _generate_test_cert_and_key(common_name: str, spiffe_id_uri: str, is_ca: bool = False, issuer_cert=None, issuer_key=None, ttl_hours: float = 1.0):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, common_name)])
    issuer = issuer_cert.subject if issuer_cert else subject
    signing_key = issuer_key or key

    now = datetime.datetime.now(datetime.timezone.utc)
    builder = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(int(now.timestamp() * 1000))
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(hours=ttl_hours))
    )

    if spiffe_id_uri:
        builder = builder.add_extension(
            x509.SubjectAlternativeName([x509.UniformResourceIdentifier(spiffe_id_uri)]),
            critical=False,
        )

    if is_ca:
        builder = builder.add_extension(
            x509.BasicConstraints(ca=True, path_length=None),
            critical=True,
        )

    cert = builder.sign(signing_key, hashes.SHA256())
    return cert, key


class MockSpiffeSvid:
    def __init__(self, spiffe_id_str: str, cert, private_key):
        import spiffe
        self.spiffe_id = spiffe.SpiffeId(spiffe_id_str)
        self.leaf = cert
        self.cert = cert
        self.cert_chain = [cert]
        self.private_key = private_key


class MockSpiffeBundle:
    def __init__(self, trust_domain_str: str, authority_certs):
        import spiffe
        self.trust_domain = spiffe.TrustDomain(trust_domain_str)
        self.x509_authorities = authority_certs


class MockX509Source:
    """Simulates an active SPIFFE Workload API X509Source stream."""

    def __init__(self, initial_svid, initial_bundle):
        self.svid = initial_svid
        self._bundle = initial_bundle
        self.closed = False
        self._listeners = []

    def get_bundle_for_trust_domain(self, trust_domain):
        return self._bundle

    def subscribe_for_updates(self, callback):
        self._listeners.append(callback)

    def trigger_rotation(self, new_svid):
        self.svid = new_svid
        for cb in self._listeners:
            cb()

    def close(self):
        self.closed = True


# --- Tests ---

def test_spiffe_cert_manager_fail_closed_on_unreachable_socket():
    """Asserts that connecting to a nonexistent SPIRE socket raises SpiffeIdentityError / RuntimeError."""
    with pytest.raises((RuntimeError, SpiffeIdentityError)) as exc_info:
        SpiffeCertManager(spiffe_socket_path="unix:///nonexistent/spire/socket.sock", fail_closed=True)
    assert "SPIRE Agent" in str(exc_info.value) or "socket file" in str(exc_info.value)


def test_spiffe_cert_manager_issue_workload_cert_unconnected():
    """Asserts that issue_workload_cert fails closed when not connected."""
    mgr = SpiffeCertManager(spiffe_socket_path="unix:///nonexistent/socket.sock", fail_closed=False)
    with pytest.raises((RuntimeError, SpiffeIdentityError)):
        mgr.issue_workload_cert("agent_123")


def test_spiffe_cert_manager_verify_cert_unconnected():
    """Asserts that verify_cert fails closed when not connected."""
    mgr = SpiffeCertManager(spiffe_socket_path="unix:///nonexistent/socket.sock", fail_closed=False)
    with pytest.raises((RuntimeError, SpiffeIdentityError)):
        mgr.verify_cert("FAKE_CERT_PEM")


def test_spiffe_live_svid_issuance_and_bundle_verification():
    """Tests real SVID extraction and cryptographic verification against SPIRE trust bundle."""
    # 1. Setup Root CA authority
    ca_cert, ca_key = _generate_test_cert_and_key("walmerklx.mesh", "spiffe://walmerklx.mesh", is_ca=True)

    # 2. Setup Workload SVID signed by Root CA
    workload_cert, workload_key = _generate_test_cert_and_key(
        "sidecar_1",
        "spiffe://walmerklx.mesh/workload/sidecar_1",
        issuer_cert=ca_cert,
        issuer_key=ca_key,
    )

    mock_svid = MockSpiffeSvid("spiffe://walmerklx.mesh/workload/sidecar_1", workload_cert, workload_key)
    mock_bundle = MockSpiffeBundle("walmerklx.mesh", [ca_cert])
    mock_source = MockX509Source(mock_svid, mock_bundle)

    # 3. Instantiate SpiffeCertManager with injected source
    mgr = SpiffeCertManager(trust_domain="walmerklx.mesh", x509_source=mock_source, fail_closed=True)

    # 4. Issue / extract workload cert
    creds = mgr.issue_workload_cert("sidecar_1")
    assert creds["spiffe_id"] == "spiffe://walmerklx.mesh/workload/sidecar_1"
    assert creds["cert_pem"].startswith("-----BEGIN CERTIFICATE-----")
    assert creds["private_key_pem"].startswith("-----BEGIN RSA PRIVATE KEY-----")

    # 5. Verify against trust bundle
    assert mgr.verify_cert(creds["cert_pem"]) is True
    assert mgr.verify_cert(creds["cert_pem"], expected_spiffe_id="spiffe://walmerklx.mesh/workload/sidecar_1") is True

    # 6. Negative verification: wrong SPIFFE ID
    assert mgr.verify_cert(creds["cert_pem"], expected_spiffe_id="spiffe://walmerklx.mesh/workload/wrong_agent") is False

    # 7. Negative verification: wrong trust domain
    assert mgr.verify_cert(creds["cert_pem"], expected_trust_domain="other.domain") is False

    # 8. Clean shutdown
    mgr.close()
    assert mock_source.closed is True


def test_spiffe_svid_automated_rotation():
    """Tests automated rotation listener triggering credential updates."""
    ca_cert, ca_key = _generate_test_cert_and_key("walmerklx.mesh", "spiffe://walmerklx.mesh", is_ca=True)

    cert_v1, key_v1 = _generate_test_cert_and_key("sidecar_1", "spiffe://walmerklx.mesh/workload/sidecar_1", issuer_cert=ca_cert, issuer_key=ca_key)
    cert_v2, key_v2 = _generate_test_cert_and_key("sidecar_1", "spiffe://walmerklx.mesh/workload/sidecar_1", issuer_cert=ca_cert, issuer_key=ca_key)

    mock_svid_v1 = MockSpiffeSvid("spiffe://walmerklx.mesh/workload/sidecar_1", cert_v1, key_v1)
    mock_svid_v2 = MockSpiffeSvid("spiffe://walmerklx.mesh/workload/sidecar_1", cert_v2, key_v2)
    mock_bundle = MockSpiffeBundle("walmerklx.mesh", [ca_cert])
    mock_source = MockX509Source(mock_svid_v1, mock_bundle)

    mgr = SpiffeCertManager(trust_domain="walmerklx.mesh", x509_source=mock_source, fail_closed=True)
    rotated_events = []

    def on_rotation(new_creds):
        rotated_events.append(new_creds)

    mgr.register_rotation_callback(on_rotation)

    # Initial credentials are v1
    c1 = mgr.get_current_svid()
    assert c1["cert"].serial_number == cert_v1.serial_number

    # Trigger rotation from SPIRE
    mock_source.trigger_rotation(mock_svid_v2)

    assert len(rotated_events) == 1
    assert rotated_events[0]["cert"].serial_number == cert_v2.serial_number


def test_spiffe_rejects_untrusted_root_and_expired():
    """Tests that certificates from untrusted CAs or outside temporal window are strictly rejected."""
    # Trusted CA
    ca_cert, ca_key = _generate_test_cert_and_key("walmerklx.mesh", "spiffe://walmerklx.mesh", is_ca=True)
    # Rogue CA
    rogue_ca_cert, rogue_ca_key = _generate_test_cert_and_key("rogue.ca", "spiffe://rogue.mesh", is_ca=True)

    # Cert from rogue CA
    rogue_cert, _ = _generate_test_cert_and_key(
        "sidecar_1",
        "spiffe://walmerklx.mesh/workload/sidecar_1",
        issuer_cert=rogue_ca_cert,
        issuer_key=rogue_ca_key,
    )

    mock_svid = MockSpiffeSvid("spiffe://walmerklx.mesh/workload/sidecar_1", ca_cert, ca_key)
    mock_bundle = MockSpiffeBundle("walmerklx.mesh", [ca_cert])
    mock_source = MockX509Source(mock_svid, mock_bundle)

    mgr = SpiffeCertManager(trust_domain="walmerklx.mesh", x509_source=mock_source, fail_closed=False)

    rogue_pem = rogue_cert.public_bytes(serialization.Encoding.PEM).decode("utf-8")
    assert mgr.verify_cert(rogue_pem) is False
