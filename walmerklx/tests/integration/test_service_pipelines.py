"""Integration tests spanning Gateway -> Mesh -> Orchestrator -> Model/Tool Gateways & SPIFFE auth."""

from __future__ import annotations

import pytest

from gateway_engine import (
    CompletionGatewayRequest,
    LLMProvider,
    ModelGatewayEngine,
    ProviderResult,
)
from walmerklx_platform.common.auth import strip_untrusted_identity_headers
from walmerklx_platform.common.workload_identity import (
    EphemeralDevSigner,
    JwtSvidManager,
    RevocationRegistry,
    WorkloadRequestContext,
)

pytestmark = pytest.mark.integration


class _StubModelProvider(LLMProvider):
    @property
    def name(self) -> str:
        return "groq"

    def generate(self, *, model, messages, temperature, max_tokens) -> ProviderResult:
        return ProviderResult(text="Integration summary complete.", prompt_tokens=18, completion_tokens=12)


def test_gateway_to_mesh_header_sanitization_and_session(service_clients, auth_header_factory):
    gw = service_clients["walmerklx-gateway"]
    hdrs = auth_header_factory(tenant_id="tenant-alpha", scopes=("read",))
    spoofed = {
        **hdrs,
        "X-Tenant-Id": "tenant-evil",
        "X-User-Role": "superadmin",
        "X-Admin": "true",
    }

    # Gateway validates server-side token, ignores spoofed headers
    resp = gw.get("/v1/session", headers=spoofed)
    assert resp.status_code == 200
    assert resp.json()["tenant_id"] == "tenant-alpha"
    assert "superadmin" not in resp.json().get("roles", [])

    cleaned = strip_untrusted_identity_headers(spoofed)
    assert "X-Tenant-Id" not in cleaned
    assert "X-User-Role" not in cleaned
    assert "X-Admin" not in cleaned


def test_mesh_to_orchestrator_policy_gate_and_context_propagation(service_clients, auth_header_factory):
    policy = service_clients["walmerklx-policy"]
    orchestrator = service_clients["walmerklx-agent-orchestrator"]
    hdrs = auth_header_factory(tenant_id="tenant-alpha", scopes=("read", "orchestrator:run"))

    # Policy approves safe action
    pol_ok = policy.post(
        "/v1/authorize",
        headers=hdrs,
        json={"tenant_id": "tenant-alpha", "agent_id": "analyst", "action": "summarize", "resource": "doc", "risk_score": 0.1},
    )
    assert pol_ok.status_code == 200
    assert pol_ok.json()["decision"] == "ALLOW"

    # Orchestrator health accepts and echoes full 11-field workload context
    ctx = WorkloadRequestContext(
        trace_id="trc_int_1",
        request_id="req_int_1",
        tenant_id="tenant-alpha",
        source_workload_id="spiffe://dev.walmerklx.internal/service/walmerklx-gateway",
        destination_workload_id="spiffe://dev.walmerklx.internal/service/walmerklx-agent-orchestrator",
        agent_id="spiffe://dev.walmerklx.internal/agent/analyst",
        user_id="alice",
        capability_id="cap_int_1",
        policy_decision_id="pol_int_1",
        parent_task_id="task_int_0",
        risk_classification="LOW",
    )
    orch_resp = orchestrator.get("/health", headers={**hdrs, **ctx.to_headers()})
    assert orch_resp.status_code == 200
    for k, v in ctx.to_headers().items():
        assert orch_resp.headers.get(k) == v


def test_orchestrator_to_model_gateway_pipeline_with_dlp_and_audit():
    engine = ModelGatewayEngine(providers={"groq": _StubModelProvider()})
    resp = engine.complete(
        CompletionGatewayRequest(
            tenant_id="tenant-alpha",
            agent_id="analyst",
            model="openai/gpt-oss-20b",
            messages=[{"role": "user", "content": "Summarize ticket for alice@example.com"}],
            request_nonce="int-nonce-1",
        )
    )
    assert resp["final_policy_decision"] == "ALLOW"
    assert resp["redaction_result"]["inbound_redactions"] >= 1
    assert engine.verify_audit_chain("tenant-alpha")["valid"] is True


def test_tool_gateway_integration_enforces_allowlist_and_tenant(service_clients, auth_header_factory):
    tool_gw = service_clients["walmerklx-tool-gateway"]
    hdrs = auth_header_factory(tenant_id="tenant-alpha", scopes=("tools:invoke", "read"))

    denied = tool_gw.post(
        "/v1/tools/invoke",
        headers=hdrs,
        json={"tenant_id": "tenant-alpha", "agent_id": "a1", "tool_name": "drop_prod_db"},
    )
    assert denied.status_code == 403

    cross_tenant = tool_gw.post(
        "/v1/tools/invoke",
        headers=hdrs,
        json={"tenant_id": "tenant-beta", "agent_id": "a1", "tool_name": "benign_math"},
    )
    assert cross_tenant.status_code == 403


def test_spiffe_authentication_end_to_end(service_clients, auth_header_factory):
    id_svc = service_clients["walmerklx-identity"]
    hdrs = auth_header_factory(tenant_id="tenant-alpha", scopes=("identity:write", "identity:read"))

    issued = id_svc.post(
        "/v1/svid/jwt/issue",
        headers=hdrs,
        json={
            "tenant_id": "tenant-alpha",
            "spiffe_id": "spiffe://dev.walmerklx.internal/service/walmerklx-agent-orchestrator",
            "audience": "spiffe://dev.walmerklx.internal/service/walmerklx-tool-gateway",
            "ttl_seconds": 120,
        },
    )
    assert issued.status_code == 200
    token = issued.json()["token"]
    jti = issued.json()["jti"]

    verified = id_svc.post(
        "/v1/svid/jwt/verify",
        json={"token": token, "expected_audience": "spiffe://dev.walmerklx.internal/service/walmerklx-tool-gateway"},
    )
    assert verified.status_code == 200
    assert verified.json()["valid"] is True

    # Revoke and confirm immediate cross-service rejection
    rev = id_svc.post("/v1/svid/revoke", headers=hdrs, json={"tenant_id": "tenant-alpha", "jti": jti})
    assert rev.status_code == 200
    after_rev = id_svc.post(
        "/v1/svid/jwt/verify",
        json={"token": token, "expected_audience": "spiffe://dev.walmerklx.internal/service/walmerklx-tool-gateway"},
    )
    assert after_rev.status_code == 401
