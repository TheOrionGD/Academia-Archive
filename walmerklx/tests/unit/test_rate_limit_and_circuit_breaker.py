"""Unit tests for token-bucket rate limiting and adaptive circuit breakers."""

from __future__ import annotations

import time

import pytest

from conftest import load_module_from_path

_cb_mod = load_module_from_path("walmerklx-gateway/gateway/circuit_breaker.py", "walmerklx_gw_circuit_breaker")
_tl_mod = load_module_from_path("walmerklx-gateway/gateway/token_limiter.py", "walmerklx_gw_token_limiter")
AgentCircuitBreaker = _cb_mod.AgentCircuitBreaker
CircuitBreakerOpenException = _cb_mod.CircuitBreakerOpenException
CircuitState = _cb_mod.CircuitState
RunawayCostError = _tl_mod.RunawayCostError
TokenBucketLimiter = _tl_mod.TokenBucketLimiter
TokenLimitExceeded = _tl_mod.TokenLimitExceeded

pytestmark = pytest.mark.unit


def test_rate_limiter_enforces_rpm_tpm_and_hourly_budget():
    limiter = TokenBucketLimiter(default_max_rpm=2, default_max_tpm=500, default_hourly_budget_usd=0.001, default_cost_per_1k=0.002)

    r1 = limiter.consume("agent-rpm", estimated_tokens=100)
    assert r1["allowed"] is True
    r2 = limiter.consume("agent-rpm", estimated_tokens=100)
    assert r2["allowed"] is True

    with pytest.raises(TokenLimitExceeded) as exc_rpm:
        limiter.consume("agent-rpm", estimated_tokens=50)
    assert exc_rpm.value.limit_type == "RPM"

    # TPM enforcement
    limiter.set_agent_limits("agent-tpm", max_rpm=100, max_tpm=150, hourly_budget_usd=10.0)
    assert limiter.consume("agent-tpm", estimated_tokens=100)["allowed"] is True
    with pytest.raises(TokenLimitExceeded) as exc_tpm:
        limiter.consume("agent-tpm", estimated_tokens=100)
    assert exc_tpm.value.limit_type == "TPM"

    # Hourly USD budget enforcement
    limiter.set_agent_limits("agent-bud", max_rpm=100, max_tpm=100_000, hourly_budget_usd=0.0005)
    with pytest.raises(TokenLimitExceeded) as exc_bud:
        limiter.consume("agent-bud", estimated_tokens=1000)
    assert exc_bud.value.limit_type == "HOURLY_BUDGET"


def test_rate_limiter_detects_runaway_cost_surge():
    limiter = TokenBucketLimiter(default_max_rpm=100, default_max_tpm=100_000, default_hourly_budget_usd=50.0)
    bucket = limiter._get_or_create_bucket("agent-surge")
    now = time.time()
    # Prior 60s baseline: 1200 tokens
    bucket.history_windows = [(now - 60.0, 1200), (now - 5.0, 3000)]

    with pytest.raises(RunawayCostError) as exc:
        limiter.consume("agent-surge", estimated_tokens=500)
    assert exc.value.surge_factor > 3.5


def test_circuit_breaker_failure_threshold_and_recovery():
    cb = AgentCircuitBreaker(failure_threshold=2, cooldown_seconds=0.05)
    assert cb.check_call("a", "b")["circuit_state"] == "CLOSED"

    cb.record_failure("b", "timeout")
    assert cb.get_status("b")["state"] == CircuitState.CLOSED.value

    cb.record_failure("b", "502 bad gateway")
    assert cb.get_status("b")["state"] == CircuitState.OPEN.value

    with pytest.raises(CircuitBreakerOpenException):
        cb.check_call("a", "b")

    time.sleep(0.08)
    assert cb.get_status("b")["state"] == CircuitState.HALF_OPEN.value
    assert cb.check_call("a", "b")["circuit_state"] == "HALF_OPEN"

    cb.record_success("b")
    assert cb.get_status("b")["state"] == CircuitState.CLOSED.value


def test_circuit_breaker_detects_cycles_max_hops_and_ping_pong():
    cb = AgentCircuitBreaker(max_hops=3, ping_pong_window_seconds=10.0, ping_pong_threshold=4)

    # Cyclic invocation A -> B -> A
    with pytest.raises(CircuitBreakerOpenException, match="Cyclic"):
        cb.check_call("b", "a", trace_chain=["a", "b"])

    # Max hop limit
    with pytest.raises(CircuitBreakerOpenException, match="hop limit"):
        cb.check_call("c", "d", trace_chain=["a", "b", "c"])

    # Rapid bilateral ping-pong storm
    cb.reset("x")
    cb.reset("y")
    cb.check_call("x", "y")
    cb.check_call("y", "x")
    cb.check_call("x", "y")
    with pytest.raises(CircuitBreakerOpenException, match="ping-pong"):
        cb.check_call("y", "x")
