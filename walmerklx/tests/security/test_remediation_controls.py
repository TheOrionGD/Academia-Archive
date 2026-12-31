"""Security regression tests for remediated Bandit findings."""

from __future__ import annotations

import pytest

from tests.conftest import load_module_from_path


@pytest.mark.security
def test_soar_terminate_port_rejects_invalid_and_injection_inputs():
    soar_mod = load_module_from_path("walmerklx-admin-api/soar/response.py", "test_soar_response_sec")
    orchestrator = soar_mod.SOAROrchestrator()

    for bad_port in (0, -1, 65536, 99999, True, False, "8000; calc", "8000 | whoami", None):
        msg = orchestrator._terminate_agent_on_port(bad_port)  # type: ignore[arg-type]
        assert msg.startswith("Refused invalid port"), f"Expected refusal for {bad_port!r}, got: {msg}"


@pytest.mark.security
def test_webhook_anchor_url_validation_blocks_ssrf_and_bad_schemes():
    from audit.storage import validate_webhook_url as validate

    blocked_urls = [
        "file:///etc/passwd",
        "ftp://example.com/anchor",
        "http://example.com/anchor",
        "https://user:pass@example.com/anchor",
        "https://localhost/anchor",
        "https://127.0.0.1/anchor",
        "https://[::1]/anchor",
        "https://[::ffff:127.0.0.1]/anchor",
        "https://169.254.169.254/latest/meta-data/",
        "https://169.254.170.2/v2/credentials",
        "https://metadata.google.internal/computeMetadata/v1/",
        "https://10.0.0.1/internal",
        "https://192.168.1.10/internal",
        "https://172.16.0.5/internal",
        "https://sub.localhost/anchor",
    ]
    for url in blocked_urls:
        with pytest.raises(ValueError):
            validate(url)

    assert validate("https://transparency.example.com/v1/anchors") == "https://transparency.example.com/v1/anchors"
    assert validate("http://transparency.example.com/v1/anchors", allow_http=True) == "http://transparency.example.com/v1/anchors"


@pytest.mark.security
def test_fast_revocation_filter_uses_sha256_double_hashing():
    rev_mod = load_module_from_path("walmerklx-identity/mesh/fast_revocation.py", "test_fast_rev_sec")
    filt = rev_mod.FastRevocationIndex(size_bits=4096, num_hashes=4)
    filt.add_revocation("sig-test-001")
    assert filt.is_revoked("sig-test-001") is True
    assert filt.is_revoked("sig-test-999") is False
    assert len(filt._get_hashes("sig-test-001")) == 4
