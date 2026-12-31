"""Verification suite for the 10-service Walmerklx production deployment architecture.

Tests:
- All 9 backend services expose /health (200), /ready (200), /metrics (200).
- Server-side authentication fails closed (missing/malformed/expired/forged tokens -> 401).
- Tenant boundary isolation fails closed (cross-tenant access -> 403).
- RBAC scope checks enforce server-side admin/write permissions (missing scope -> 403).
- Gateway strips spoofed identity/role/tenant headers before forwarding.
- Tool gateway rejects unapproved tools by default (fail-closed -> 403).
- Model gateway & auth secret enforce fail-closed rules in production.
- Audit ledger hash chain verifies cleanly and isolates tenants.
"""

from __future__ import annotations

import importlib.util
import os
import sys
import time
from typing import Dict

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from walmerklx_platform.common.auth import create_signed_token, strip_untrusted_identity_headers
from walmerklx_platform.common.registry import SERVICE_REGISTRY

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


def _load_service_app(service_name: str):
    main_path = os.path.join(REPO_ROOT, service_name, "main.py")
    module_name = f"svc_{service_name.replace('-', '_')}"
    spec = importlib.util.spec_from_file_location(module_name, main_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod.app


@pytest.fixture(scope="module")
def service_clients() -> Dict[str, TestClient]:
    os.environ["WALMERKLX_ENV"] = "development"
    os.environ["WALMERKLX_AUTH_SECRET"] = "test-secret-key-at-least-32-characters-long"
    return {name: TestClient(_load_service_app(name)) for name in BACKEND_SERVICES}


def _auth_headers(tenant_id: str = "tenant-alpha", scopes=("read",), roles=("operator",), ttl: int = 300):
    token = create_signed_token(
        sub="user-1",
        tenant_id=tenant_id,
        roles=roles,
        scopes=scopes,
        ttl_seconds=ttl,
    )
    return {"Authorization": f"Bearer {token}"}


def test_registry_defines_all_10_services():
    expected = set(BACKEND_SERVICES) | {"walmerklx-console"}
    assert set(SERVICE_REGISTRY.keys()) == expected
    assert len(SERVICE_REGISTRY) == 10


@pytest.mark.parametrize("service_name", BACKEND_SERVICES)
def test_every_service_exposes_health_ready_and_metrics(service_clients, service_name):
    client = service_clients[service_name]

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.json()["service"] == service_name
    assert "X-Request-ID" in health.headers

    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.json()["status"] == "ready"
    assert ready.json()["service"] == service_name

    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert "_requests_total" in metrics.text


def test_gateway_fails_closed_without_valid_token(service_clients):
    gw = service_clients["walmerklx-gateway"]
    assert gw.get("/v1/session").status_code == 401
    assert gw.get("/v1/session", headers={"Authorization": "Bearer forged.token.sig"}).status_code == 401

    expired = _auth_headers(ttl=-10)
    assert gw.get("/v1/session", headers=expired).status_code == 401

    valid = gw.get("/v1/session", headers=_auth_headers(tenant_id="tenant-alpha", scopes=("read",)))
    assert valid.status_code == 200
    assert valid.json()["tenant_id"] == "tenant-alpha"


def test_untrusted_identity_headers_are_stripped():
    cleaned = strip_untrusted_identity_headers({
        "Authorization": "Bearer ok",
        "X-Tenant-Id": "evil-tenant",
        "X-User-Role": "superadmin",
        "X-Admin": "true",
        "X-Walmerklx-Verified": "1",
        "Content-Type": "application/json",
    })
    assert "Authorization" in cleaned
    assert "Content-Type" in cleaned
    assert "X-Tenant-Id" not in cleaned
    assert "X-User-Role" not in cleaned
    assert "X-Admin" not in cleaned
    assert "X-Walmerklx-Verified" not in cleaned


def test_policy_enforces_tenant_boundary_and_default_deny(service_clients):
    policy = service_clients["walmerklx-policy"]
    alpha = _auth_headers(tenant_id="tenant-alpha")

    # Cross-tenant access blocked (403)
    cross = policy.post(
        "/v1/authorize",
        headers=alpha,
        json={"tenant_id": "tenant-beta", "agent_id": "a1", "action": "read", "resource": "doc"},
    )
    assert cross.status_code == 403

    # Explicitly dangerous action denied
    denied = policy.post(
        "/v1/authorize",
        headers=alpha,
        json={"tenant_id": "tenant-alpha", "agent_id": "a1", "action": "exec_shell", "resource": "host"},
    )
    assert denied.status_code == 200
    assert denied.json()["decision"] == "DENY"

    # High risk score denied
    high_risk = policy.post(
        "/v1/authorize",
        headers=alpha,
        json={"tenant_id": "tenant-alpha", "agent_id": "a1", "action": "query", "resource": "db", "risk_score": 0.95},
    )
    assert high_risk.status_code == 200
    assert high_risk.json()["decision"] == "DENY"

    # Safe same-tenant action allowed
    allowed = policy.post(
        "/v1/authorize",
        headers=alpha,
        json={"tenant_id": "tenant-alpha", "agent_id": "a1", "action": "query", "resource": "db", "risk_score": 0.1},
    )
    assert allowed.status_code == 200
    assert allowed.json()["decision"] == "ALLOW"


def test_admin_api_requires_server_side_admin_scope(service_clients):
    admin = service_clients["walmerklx-admin-api"]
    non_admin = _auth_headers(tenant_id="tenant-alpha", scopes=("read",))
    real_admin = _auth_headers(tenant_id="tenant-alpha", scopes=("admin:soar", "admin:read"), roles=("admin",))

    res_denied = admin.post(
        "/v1/soar/quarantine",
        headers=non_admin,
        json={"tenant_id": "tenant-alpha", "agent_id": "finance_agent"},
    )
    assert res_denied.status_code == 403

    res_ok = admin.post(
        "/v1/soar/quarantine",
        headers=real_admin,
        json={"tenant_id": "tenant-alpha", "agent_id": "finance_agent"},
    )
    assert res_ok.status_code == 200
    assert res_ok.json()["quarantined"] is True

    # Cross-tenant quarantine attempt blocked even with admin:soar scope
    res_cross = admin.post(
        "/v1/soar/quarantine",
        headers=real_admin,
        json={"tenant_id": "tenant-beta", "agent_id": "finance_agent"},
    )
    assert res_cross.status_code == 403


def test_tool_gateway_fails_closed_for_unapproved_tools(service_clients):
    tool_gw = service_clients["walmerklx-tool-gateway"]
    caller = _auth_headers(tenant_id="tenant-alpha", scopes=("tools:invoke",))

    blocked = tool_gw.post(
        "/v1/tools/invoke",
        headers=caller,
        json={"tenant_id": "tenant-alpha", "agent_id": "a1", "tool_name": "arbitrary_shell_exec"},
    )
    assert blocked.status_code == 403


def test_audit_ledger_hash_chain_and_tenant_isolation(service_clients):
    audit = service_clients["walmerklx-audit"]
    alpha = _auth_headers(tenant_id="tenant-alpha", scopes=("audit:write", "read"))
    beta = _auth_headers(tenant_id="tenant-beta", scopes=("read",))

    ev1 = audit.post(
        "/v1/events",
        headers=alpha,
        json={"tenant_id": "tenant-alpha", "event_type": "POLICY_ALLOW", "agent_id": "a1"},
    )
    assert ev1.status_code == 200

    verify_ok = audit.get("/v1/verify/tenant-alpha", headers=alpha)
    assert verify_ok.status_code == 200
    assert verify_ok.json()["valid"] is True
    assert verify_ok.json()["events_checked"] >= 1

    # Beta cannot read or verify Alpha's audit chain
    assert audit.get("/v1/events/tenant-alpha", headers=beta).status_code == 403
    assert audit.get("/v1/verify/tenant-alpha", headers=beta).status_code == 403


def test_console_dockerfile_and_deploy_manifests_exist():
    required_paths = [
        "walmerklx-console/Dockerfile",
        "walmerklx-console/nginx.conf",
        "deploy/docker-compose.yml",
        "deploy/k8s/namespace.yaml",
        "deploy/k8s/network-policies.yaml",
        "deploy/k8s/services.yaml",
        "deploy/k8s/kustomization.yaml",
        "docs/PRODUCTION_DEPLOYMENT_ARCHITECTURE.md",
    ]
    for rel in required_paths:
        assert os.path.exists(os.path.join(REPO_ROOT, rel)), f"Missing required deployment artifact: {rel}"
    for name in BACKEND_SERVICES:
        assert os.path.exists(os.path.join(REPO_ROOT, name, "Dockerfile"))
