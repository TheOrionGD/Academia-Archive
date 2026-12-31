"""Tests ensuring release gates never report production readiness on incomplete stacks."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
_SPEC = importlib.util.spec_from_file_location("check_release_gates", REPO_ROOT / "scripts" / "check_release_gates.py")
assert _SPEC and _SPEC.loader
gates_mod = importlib.util.module_from_spec(_SPEC)
sys.modules["check_release_gates"] = gates_mod
_SPEC.loader.exec_module(gates_mod)


def _all_healthy_runtime() -> dict[str, str]:
    return {svc: "healthy" for svc in gates_mod.REQUIRED_SERVICES}


def _passing_repo_gates() -> list:
    return [gates_mod.GateResult(1, "stub", "PASS", "ok", "repository_gates")]


@pytest.mark.security
def test_skipped_gateway_cannot_produce_production_ready():
    runtime = _all_healthy_runtime()
    runtime["walmerklx-gateway"] = "skipped"
    report = gates_mod.evaluate_release_readiness(
        runtime_status=runtime,
        repo_gates=_passing_repo_gates(),
        pyright_errors=0,
        high_or_critical_vulns=0,
    )
    assert report["overall_status"] == "FAIL"
    assert report["readiness"]["staging_validation_ready"] is False
    assert report["readiness"]["production_deployment_ready"] is False
    assert report["readiness"]["ga_release_ready"] is False


@pytest.mark.security
def test_failed_identity_cannot_produce_production_ready():
    runtime = _all_healthy_runtime()
    runtime["walmerklx-identity"] = "fail_closed"
    report = gates_mod.evaluate_release_readiness(
        runtime_status=runtime,
        repo_gates=_passing_repo_gates(),
        pyright_errors=0,
        high_or_critical_vulns=0,
    )
    assert report["overall_status"] == "FAIL"
    assert report["readiness"]["staging_validation_ready"] is False
    assert report["readiness"]["production_deployment_ready"] is False


@pytest.mark.security
def test_missing_runtime_status_blocks_staging_and_production():
    report = gates_mod.evaluate_release_readiness(
        runtime_status=None,
        repo_gates=_passing_repo_gates(),
        pyright_errors=0,
        high_or_critical_vulns=0,
    )
    assert report["overall_status"] == "BLOCKED"
    assert report["readiness"]["local_development_ready"] is True
    assert report["readiness"]["staging_validation_ready"] is False
    assert report["readiness"]["production_deployment_ready"] is False


@pytest.mark.security
def test_pyright_errors_and_high_vulns_fail_repository_gates():
    report = gates_mod.evaluate_release_readiness(
        runtime_status=_all_healthy_runtime(),
        repo_gates=_passing_repo_gates(),
        pyright_errors=5,
        high_or_critical_vulns=1,
    )
    assert report["overall_status"] == "FAIL"
    assert report["readiness"]["local_development_ready"] is False
    assert report["readiness"]["production_deployment_ready"] is False
