"""Canonical environment configuration and fail-closed security validation.

Shared by Walmerklx Mesh and ADK Playground services.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import List
from urllib.parse import urlparse

VALID_ENVS = ("development", "local-production", "staging", "production")

_TRUE_VALUES = ("1", "true", "yes", "on")
_LOCAL_HOSTS = ("localhost", "127.0.0.1", "0.0.0.0", "::1")
REPO_ROOT = Path(__file__).resolve().parents[2]
ROOT_ENV_PATH = REPO_ROOT / ".env"


def load_root_env(*, override: bool = False) -> bool:
    """Load the single global repository-root .env file if it exists.

    Never overwrites variables already set in the process environment unless
    override=True is explicitly requested.
    """
    if not ROOT_ENV_PATH.is_file():
        return False
    for raw_line in ROOT_ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            continue
        if override or key not in os.environ:
            os.environ[key] = value
    return True


def get_env_name() -> str:
    """Resolve canonical WALMERKLX_ENV (defaults to 'development')."""
    raw = os.getenv("WALMERKLX_ENV", "").strip().lower()
    if raw in ("prod", "production"):
        return "production"
    if raw in ("local-production", "local_production", "local-prod"):
        return "local-production"
    if raw in ("stage", "staging"):
        return "staging"
    if raw in ("dev", "development"):
        return "development"

    # Backwards compatibility with legacy WALMERKLX_PROD flag
    if os.getenv("WALMERKLX_PROD", "").strip().lower() in ("true", "1", "yes", "production"):
        return "production"

    return "development"


def is_production() -> bool:
    return get_env_name() == "production"


def is_local_production() -> bool:
    return get_env_name() == "local-production"


def is_staging() -> bool:
    return get_env_name() == "staging"


def is_development() -> bool:
    return get_env_name() == "development"


def is_mock_llm_enabled() -> bool:
    return os.getenv("MOCK_LLM", "0").strip().lower() in _TRUE_VALUES


def is_integration_test_mode() -> bool:
    return os.getenv("INTEGRATION_TEST", "FALSE").strip().lower() in _TRUE_VALUES


def _is_valid_key(key: str) -> bool:
    return bool(key) and not key.startswith("your_") and key.lower() not in ("mock", "test", "placeholder")


def get_llm_provider_status() -> dict[str, str]:
    """Return non-secret presence status for external LLM providers (never returns key values)."""
    gemini_key = (
        os.getenv("GEMINI_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
        or os.getenv("GOOGLE_GENAI_API_KEY")
        or ""
    ).strip()
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    return {
        "gemini": "present" if _is_valid_key(gemini_key) else "missing",
        "groq": "present" if _is_valid_key(groq_key) else "missing",
    }


def format_llm_diagnostic() -> str:
    """Format safe startup diagnostic showing only presence/absence of LLM keys."""
    status = get_llm_provider_status()
    return (
        f"Gemini key: {status['gemini']} | "
        f"Groq key: {status['groq']} | "
        f"MOCK_LLM: {'enabled' if is_mock_llm_enabled() else 'disabled'} "
        "(Key values: never printed)"
    )


def has_live_llm_key() -> bool:
    status = get_llm_provider_status()
    return status["gemini"] == "present" or status["groq"] == "present"


def get_cors_origins() -> List[str]:
    """Return validated CORS origins for the active environment."""
    raw = os.getenv("WALMERKLX_CORS_ORIGINS", "").strip()
    env = get_env_name()
    if env in ("production", "staging"):
        if not raw:
            raise RuntimeError(
                f"CRITICAL SECURITY ENFORCEMENT: WALMERKLX_CORS_ORIGINS must be explicitly set in {env}."
            )
        origins = [o.strip() for o in raw.split(",") if o.strip()]
        if not origins or "*" in origins:
            raise RuntimeError(
                f"CRITICAL SECURITY ENFORCEMENT: Wildcard CORS ('*') is forbidden in {env}."
            )
        return origins

    if raw:
        return [o.strip() for o in raw.split(",") if o.strip()]

    # Explicit local development defaults
    return [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:8002",
        "http://127.0.0.1:8002",
    ]


def _is_local_url(url: str) -> bool:
    if not url:
        return False
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    return host in _LOCAL_HOSTS


def validate_runtime_config(
    *,
    service: str,
    require_llm: bool = False,
    require_spiffe: bool = False,
    require_data_plane: bool = False,
) -> None:
    """Fail-closed validation of runtime configuration for staging/production."""
    env = get_env_name()
    errors: List[str] = []

    if env in ("production", "staging"):
        if is_mock_llm_enabled():
            errors.append(f"MOCK_LLM cannot be enabled in {env}.")
        if is_integration_test_mode():
            errors.append(f"INTEGRATION_TEST cannot be enabled in {env}.")
        if require_llm and not has_live_llm_key():
            errors.append(
                f"{env.capitalize()} requires a live LLM API key (GEMINI_API_KEY, GOOGLE_API_KEY, or GROQ_API_KEY)."
            )

        # Validate CORS configuration
        try:
            get_cors_origins()
        except RuntimeError as exc:
            errors.append(str(exc))

    if env == "production":
        if require_spiffe:
            spiffe_enforce_raw = os.getenv("SPIFFE_ENFORCE", "true").strip().lower()
            if spiffe_enforce_raw not in _TRUE_VALUES:
                errors.append("SPIFFE_ENFORCE cannot be disabled in production.")
            if not os.getenv("SPIFFE_ENDPOINT_SOCKET", "").strip():
                errors.append("SPIFFE_ENDPOINT_SOCKET must be set in production.")

        if require_data_plane:
            from walmerklx_platform.common.data_architecture import validate_production_data_config

            errors.extend(validate_production_data_config())

        for var_name in ("WALMERKLX_MESH_URL", "WALMERKLX_PLAYGROUND_URL"):
            val = os.getenv(var_name, "").strip()
            if val and _is_local_url(val):
                errors.append(f"{var_name} cannot point to a development localhost endpoint in production: {val}")

    if errors:
        joined = "; ".join(errors)
        raise RuntimeError(f"CRITICAL SECURITY ENFORCEMENT [{service}/{env}]: {joined}")
