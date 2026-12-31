"""Shared pytest fixtures and path bootstrapping for the Walmerklx 5-layer test strategy."""

from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
from typing import Callable, Dict

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

SERVICE_DIRS = [
    REPO_ROOT,
    os.path.join(REPO_ROOT, "walmerklx-gateway"),
    os.path.join(REPO_ROOT, "walmerklx-identity"),
    os.path.join(REPO_ROOT, "walmerklx-policy"),
    os.path.join(REPO_ROOT, "walmerklx-agent-orchestrator"),
    os.path.join(REPO_ROOT, "walmerklx-tool-gateway"),
    os.path.join(REPO_ROOT, "walmerklx-model-gateway"),
    os.path.join(REPO_ROOT, "walmerklx-audit"),
    os.path.join(REPO_ROOT, "walmerklx-telemetry"),
    os.path.join(REPO_ROOT, "walmerklx-admin-api"),
]

for _d in SERVICE_DIRS:
    if os.path.isdir(_d) and _d not in sys.path:
        sys.path.insert(0, _d)

from walmerklx_platform.common.auth import create_signed_token

BACKEND_SERVICES = [
    "walmerklx-gateway",
    "walmerklx-identity",
    "walmerklx-policy",
    "walmerklx-agent-orchestrator",
    "walmerklx-tool-gateway",
    "walmerklx-model-gateway",
    "walmerklx-audit",
    "walmerklx-telemetry",
    "walmerklx-admin-api",
]


def load_module_from_path(rel_path: str, alias: str):
    """Load a Python module from a repo-relative path without package name collisions."""
    if alias in sys.modules:
        return sys.modules[alias]
    abs_path = os.path.join(REPO_ROOT, rel_path)
    spec = importlib.util.spec_from_file_location(alias, abs_path)
    assert spec and spec.loader, f"Unable to load {abs_path}"
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def load_service_app(service_name: str, module_alias: str | None = None):
    main_path = os.path.join(REPO_ROOT, service_name, "main.py")
    alias = module_alias or f"test_svc_{service_name.replace('-', '_')}"
    if alias in sys.modules:
        return sys.modules[alias].app
    spec = importlib.util.spec_from_file_location(alias, main_path)
    assert spec and spec.loader, f"Unable to load {main_path}"
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod.app


@pytest.fixture(autouse=True)
def _default_test_env(monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "development")
    monkeypatch.setenv("WALMERKLX_AUTH_SECRET", "test-secret-key-at-least-32-characters-long")
    monkeypatch.delenv("SPIFFE_TRUST_DOMAIN", raising=False)
    monkeypatch.delenv("SPIFFE_ENFORCE", raising=False)


@pytest.fixture(scope="session")
def service_clients() -> Dict[str, TestClient]:
    os.environ.setdefault("WALMERKLX_ENV", "development")
    os.environ.setdefault("WALMERKLX_AUTH_SECRET", "test-secret-key-at-least-32-characters-long")
    return {name: TestClient(load_service_app(name)) for name in BACKEND_SERVICES}


@pytest.fixture
def auth_header_factory() -> Callable[..., Dict[str, str]]:
    def _factory(
        *,
        sub: str = "test-user",
        tenant_id: str = "tenant-alpha",
        roles: tuple[str, ...] = ("operator",),
        scopes: tuple[str, ...] = ("read",),
        ttl_seconds: int = 300,
    ) -> Dict[str, str]:
        token = create_signed_token(
            sub=sub,
            tenant_id=tenant_id,
            roles=roles,
            scopes=scopes,
            ttl_seconds=ttl_seconds,
        )
        return {"Authorization": f"Bearer {token}"}

    return _factory


@pytest.fixture
def temp_workspace():
    with tempfile.TemporaryDirectory(prefix="walmerklx_test_", ignore_cleanup_errors=True) as tmp:
        yield tmp
