"""Reliability and fault-injection tests covering outages, drift, overload, and crashes."""

from __future__ import annotations

import os
import time

import pytest

from audit.ledger import AuditLedger
from conftest import load_module_from_path

_cb_mod = load_module_from_path("walmerklx-gateway/gateway/circuit_breaker.py", "walmerklx_gw_circuit_breaker")
_tl_mod = load_module_from_path("walmerklx-gateway/gateway/token_limiter.py", "walmerklx_gw_token_limiter")
AgentCircuitBreaker = _cb_mod.AgentCircuitBreaker
CircuitBreakerOpenException = _cb_mod.CircuitBreakerOpenException
CircuitState = _cb_mod.CircuitState
TokenBucketLimiter = _tl_mod.TokenBucketLimiter
TokenLimitExceeded = _tl_mod.TokenLimitExceeded
from gateway_engine import (
    CompletionGatewayRequest,
    LLMProvider,
    ModelGatewayEngine,
    ModelGatewayError,
    ProviderResult,
)
from walmerklx_platform.common.auth import create_signed_token, verify_signed_token
from walmerklx_platform.common.workload_identity import (
    EphemeralDevSigner,
    JwtSvidManager,
    WorkloadIdentityError,
)
from wasm_sandbox.runner import WasmSandbox

pytestmark = pytest.mark.reliability

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
WASM_DIR = os.path.join(REPO_ROOT, "walmerklx-tool-gateway", "wasm_modules")


class _OutageProvider(LLMProvider):
    def __init__(self, name: str):
        self._name = name

    @property
    def name(self) -> str:
        return self._name

    def generate(self, *, model, messages, temperature, max_tokens) -> ProviderResult:
        raise RuntimeError("503 upstream provider outage")


class _HealthyProvider(LLMProvider):
    @property
    def name(self) -> str:
        return "groq"

    def generate(self, *, model, messages, temperature, max_tokens) -> ProviderResult:
        return ProviderResult(text="Recovered response.", prompt_tokens=10, completion_tokens=8)


def test_provider_outage_fallback_and_prod_fail_closed(monkeypatch):
    eng = ModelGatewayEngine(
        providers={"google-gemini": _OutageProvider("google-gemini"), "groq": _HealthyProvider()},
        fallback_policies={"gemini-3.5-flash-lite": ("openai/gpt-oss-20b",)},
    )
    resp = eng.complete(
        CompletionGatewayRequest(
            tenant_id="t1",
            agent_id="a1",
            model="gemini-3.5-flash-lite",
            messages=[{"role": "user", "content": "status update"}],
        )
    )
    assert resp["fallback_used"] is True
    assert resp["provider"] == "groq"

    # In production with no healthy fallback, MUST fail closed with 503
    monkeypatch.setenv("WALMERKLX_ENV", "production")
    prod_eng = ModelGatewayEngine(providers={"google-gemini": _OutageProvider("google-gemini")})
    with pytest.raises(ModelGatewayError) as exc:
        prod_eng.complete(
            CompletionGatewayRequest(
                tenant_id="t1",
                agent_id="a1",
                model="gemini-3.5-flash-lite",
                messages=[{"role": "user", "content": "status update"}],
            )
        )
    assert exc.value.status_code == 503


def test_database_outage_fails_loudly_without_corrupting_existing_ledger(temp_workspace):
    db_path = os.path.join(temp_workspace, "audit_resilience.db")
    ledger = AuditLedger(db_path=db_path)
    ledger.append_event(tenant_id="t1", event_type="INIT", agent_id="gw", actor="sys")

    # Simulate unwritable DB path by pointing a new ledger to a directory path
    bad_path = os.path.join(temp_workspace, "dir_not_db")
    os.makedirs(bad_path, exist_ok=True)
    with pytest.raises(Exception):
        AuditLedger(db_path=bad_path)

    # Original ledger remains healthy and verified
    assert ledger.verify_tenant("t1")["valid"] is True


def test_network_partition_isolated_by_circuit_breaker_and_recovers():
    cb = AgentCircuitBreaker(failure_threshold=2, cooldown_seconds=0.05)
    cb.record_failure("remote-mesh-east", "connection timed out")
    cb.record_failure("remote-mesh-east", "connection reset by peer")
    assert cb.get_status("remote-mesh-east")["state"] == CircuitState.OPEN.value

    with pytest.raises(CircuitBreakerOpenException):
        cb.check_call("gw", "remote-mesh-east")

    # Partition heals -> canary probe closes circuit
    time.sleep(0.08)
    assert cb.check_call("gw", "remote-mesh-east")["circuit_state"] == "HALF_OPEN"
    cb.record_success("remote-mesh-east")
    assert cb.get_status("remote-mesh-east")["state"] == CircuitState.CLOSED.value


def test_expired_credentials_rejected_fail_closed():
    expired_token = create_signed_token(sub="u1", tenant_id="t1", scopes=("read",), ttl_seconds=-5)
    with pytest.raises(Exception):
        verify_signed_token(expired_token)

    mgr = JwtSvidManager(signer=EphemeralDevSigner(secret=b"rel-expired-svid-secret-32-bytes"), trust_domain="dev.walmerklx.internal")
    svid = mgr.issue_jwt_svid(
        spiffe_id="spiffe://dev.walmerklx.internal/service/gw",
        audience="spiffe://dev.walmerklx.internal/service/policy",
        tenant_id="t1",
        ttl_seconds=1,
    )
    time.sleep(1.1)
    with pytest.raises(WorkloadIdentityError):
        mgr.verify_jwt_svid(svid.token, expected_audience="spiffe://dev.walmerklx.internal/service/policy")


def test_clock_drift_rejected_at_gateway_and_monotonic_in_audit(temp_workspace):
    eng = ModelGatewayEngine(providers={"groq": _HealthyProvider()}, max_clock_skew_seconds=30.0)
    with pytest.raises(ModelGatewayError) as past_exc:
        eng.complete(
            CompletionGatewayRequest(
                tenant_id="t1",
                agent_id="a1",
                model="openai/gpt-oss-20b",
                messages=[{"role": "user", "content": "past"}],
                request_timestamp=time.time() - 600,
            )
        )
    assert past_exc.value.status_code == 409

    with pytest.raises(ModelGatewayError) as future_exc:
        eng.complete(
            CompletionGatewayRequest(
                tenant_id="t1",
                agent_id="a1",
                model="openai/gpt-oss-20b",
                messages=[{"role": "user", "content": "future"}],
                request_timestamp=time.time() + 600,
            )
        )
    assert future_exc.value.status_code == 409

    # Audit ledger preserves monotonic ordering across sequential events
    ledger = AuditLedger(db_path=os.path.join(temp_workspace, "clock_audit.db"))
    e1 = ledger.append_event(tenant_id="t1", event_type="A", agent_id="a1", actor="u1")
    e2 = ledger.append_event(tenant_id="t1", event_type="B", agent_id="a1", actor="u1")
    assert e2["timestamp"] >= e1["timestamp"]
    assert ledger.verify_tenant("t1")["valid"] is True


def test_queue_overload_sheds_excess_traffic_gracefully():
    limiter = TokenBucketLimiter(default_max_rpm=3, default_max_tpm=10_000)
    allowed = 0
    throttled = 0
    for _ in range(10):
        try:
            limiter.consume("busy-agent", estimated_tokens=100)
            allowed += 1
        except TokenLimitExceeded as exc:
            assert exc.retry_after_seconds > 0
            throttled += 1
    assert allowed == 3
    assert throttled == 7


def test_duplicate_requests_rejected_idempotently():
    eng = ModelGatewayEngine(providers={"groq": _HealthyProvider()}, nonce_ttl_seconds=60.0)
    req = CompletionGatewayRequest(
        tenant_id="t1",
        agent_id="a1",
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": "transfer summary"}],
        request_nonce="dup-req-id-42",
        request_timestamp=time.time(),
    )
    eng.complete(req)
    with pytest.raises(ModelGatewayError) as exc:
        eng.complete(req)
    assert exc.value.status_code == 409


def test_partial_audit_failure_rolls_back_atomically(temp_workspace):
    ledger = AuditLedger(db_path=os.path.join(temp_workspace, "partial_audit.db"))
    e1 = ledger.append_event(tenant_id="t1", event_type="START", agent_id="a1", actor="u1")

    # Referencing a nonexistent parent node must fail atomically without corrupting chain
    with pytest.raises(ValueError, match="Parent node"):
        ledger.append_event(
            tenant_id="t1",
            event_type="ORPHAN",
            agent_id="a1",
            actor="u1",
            parent_nodes=["evt_does_not_exist"],
        )

    events = ledger.list_events("t1")
    assert len(events) == 1
    assert events[0]["event_id"] == e1["event_id"]
    assert ledger.verify_tenant("t1")["valid"] is True


def test_worker_crash_in_wasm_sandbox_recovers_cleanly():
    loop_wasm = os.path.join(WASM_DIR, "infinite_loop.wasm")
    math_wasm = os.path.join(WASM_DIR, "benign_math.wasm")
    sandbox = WasmSandbox()

    crashed = sandbox.execute_tool(loop_wasm, "run_loop", [], timeout_seconds=0.1)
    assert crashed["success"] is False
    assert crashed["status"] == "terminated"

    recovery = sandbox.recover_clean_state()
    assert "recovered" in recovery["status"].lower()

    after = sandbox.execute_tool(math_wasm, "add", [10, 15], timeout_seconds=0.5)
    assert after["success"] is True
    assert after["result"] == 25
