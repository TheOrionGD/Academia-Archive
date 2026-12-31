"""Unit tests for staging/production fail-closed defaults and release gate checker."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

from walmerklx_platform.common.walmerklx_env import get_cors_origins, validate_runtime_config


@pytest.mark.unit
def test_staging_rejects_wildcard_cors_and_mock_mode(monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "staging")
    monkeypatch.setenv("WALMERKLX_CORS_ORIGINS", "*")
    monkeypatch.setenv("MOCK_LLM", "1")
    monkeypatch.setenv("INTEGRATION_TEST", "true")

    with pytest.raises(RuntimeError, match="Wildcard CORS"):
        get_cors_origins()

    with pytest.raises(RuntimeError, match="MOCK_LLM"):
        validate_runtime_config(service="test-svc")


@pytest.mark.unit
def test_staging_accepts_explicit_cors_without_mock(monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "staging")
    monkeypatch.setenv("WALMERKLX_CORS_ORIGINS", "https://console.staging.example.com")
    monkeypatch.setenv("MOCK_LLM", "0")
    monkeypatch.setenv("INTEGRATION_TEST", "false")

    assert get_cors_origins() == ["https://console.staging.example.com"]
    validate_runtime_config(service="test-svc")


@pytest.mark.unit
def test_release_gate_evaluator_has_no_failing_in_repo_gates():
    script_path = Path(__file__).resolve().parents[2] / "scripts" / "check_release_gates.py"
    spec = importlib.util.spec_from_file_location("check_release_gates", script_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    gates = module.evaluate_gates()
    assert len(gates) == 14
    failed = [g for g in gates if g.status == "FAIL"]
    assert failed == [], f"Unexpected failing release gates: {failed}"


@pytest.mark.unit
def test_ed25519_release_bundle_sign_verify_and_tamper_detection(tmp_path):
    script_path = Path(__file__).resolve().parents[2] / "scripts" / "supply_chain" / "sign_and_verify_bundle.py"
    spec = importlib.util.spec_from_file_location("sign_and_verify_bundle", script_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    artifact = tmp_path / "release.tar.gz"
    artifact.write_bytes(b"walmerklx-artifact-payload-v1")
    bundle_dir = tmp_path / "bundle"

    module.sign_bundle([artifact], bundle_dir, ephemeral=True)
    ok, msg = module.verify_bundle(bundle_dir, repo_root=tmp_path)
    assert ok is True, msg

    # Tamper with artifact and confirm verification fails
    artifact.write_bytes(b"tampered-payload")
    ok_after, msg_after = module.verify_bundle(bundle_dir, repo_root=tmp_path)
    assert ok_after is False
    assert "mismatch" in msg_after.lower()
