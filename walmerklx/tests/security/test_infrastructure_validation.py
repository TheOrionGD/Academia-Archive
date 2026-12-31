"""Tests verifying local Docker data-plane URLs vs staging/production TLS fail-closed enforcement."""

from __future__ import annotations

import pytest

from walmerklx_platform.common.data_architecture import validate_data_plane_config, validate_production_data_config
from walmerklx_platform.common.walmerklx_env import format_llm_diagnostic, validate_runtime_config


@pytest.mark.security
def test_development_accepts_local_docker_redis_and_redpanda():
    errors = validate_data_plane_config(
        "development",
        {
            "WALMERKLX_REDIS_URL": "redis://redis:6379",
            "WALMERKLX_EVENT_BUS_URL": "redpanda://redpanda:9092",
        },
    )
    assert errors == []


@pytest.mark.security
def test_staging_rejects_plaintext_redis_and_redpanda():
    errors = validate_data_plane_config(
        "staging",
        {
            "WALMERKLX_REDIS_URL": "redis://redis:6379",
            "WALMERKLX_EVENT_BUS_URL": "redpanda://redpanda:9092",
        },
    )
    assert any("rediss://" in e for e in errors)
    assert any("TLS required" in e for e in errors)


@pytest.mark.security
def test_production_rejects_plaintext_and_local_hosts_and_missing_creds():
    errors = validate_production_data_config(
        {
            "WALMERKLX_DATABASE_URL": "postgresql://app:pw@db.example.com:5432/walmerklx",
            "WALMERKLX_REDIS_URL": "redis://redis:6379",
            "WALMERKLX_EVENT_BUS_URL": "kafka://kafka:9092",
            "WALMERKLX_AUDIT_OBJECT_STORE_URL": "",
            "WALMERKLX_LOG_SINK_URL": "",
        }
    )
    assert any("TLS encryption in transit" in e for e in errors)
    assert any("rediss://" in e for e in errors)
    assert any("local dev host" in e for e in errors)
    assert any("encrypted/durable transport" in e for e in errors)
    assert any("WALMERKLX_AUDIT_OBJECT_STORE_URL" in e for e in errors)


@pytest.mark.security
def test_llm_diagnostic_never_prints_secret_values(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "AIza-FAKE-TEST-DO-NOT-PRINT-123456")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    msg = format_llm_diagnostic()
    assert "Gemini key: present" in msg
    assert "Groq key: missing" in msg
    assert "AIza-FAKE-TEST-DO-NOT-PRINT-123456" not in msg


@pytest.mark.security
def test_staging_rejects_missing_live_llm_key(monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "staging")
    monkeypatch.setenv("WALMERKLX_CORS_ORIGINS", "https://console.staging.example.com")
    monkeypatch.setenv("MOCK_LLM", "0")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_GENAI_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="Staging requires a live LLM API key"):
        validate_runtime_config(service="walmerklx-model-gateway", require_llm=True)
