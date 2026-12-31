"""Tests for agent autonomy profiles, tool guardrails, SSRF/FS/shell blocks, idempotency, dry-run, rollback & dual control."""

from __future__ import annotations

import math
import os
import sys
import time

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TOOL_GW_DIR = os.path.join(REPO_ROOT, "walmerklx-tool-gateway")
for _p in (REPO_ROOT, TOOL_GW_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from autonomy_control import (
    AgentAutonomyProfile,
    ApprovalRecord,
    AutonomyLevel,
    AutonomyToolExecutor,
    AutonomyViolationError,
    FieldSpec,
    ToolContract,
    ToolInvocationRequest,
    ToolLimits,
    default_agent_profiles,
)
import importlib.util

from walmerklx_platform.common.auth import create_signed_token


def _load_mcp_gateway():
    path = os.path.join(TOOL_GW_DIR, "gateway", "mcp_gateway.py")
    spec = importlib.util.spec_from_file_location("mcp_gateway_mod", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.MCPGateway


def _exec(*, strict_approval_verification: bool = False) -> AutonomyToolExecutor:
    profiles = default_agent_profiles()
    profiles["readonly_agent"] = AgentAutonomyProfile("readonly_agent", AutonomyLevel.READ_ONLY, "LOW", 1.0)
    profiles["full_auto_agent"] = AgentAutonomyProfile("full_auto_agent", AutonomyLevel.FULLY_AUTOMATIC_EXECUTION, "HIGH", 10.0)
    profiles["bounded_agent"] = AgentAutonomyProfile(
        "bounded_agent",
        AutonomyLevel.BOUNDED_AUTOMATIC_EXECUTION,
        "MEDIUM",
        1.0,
        allowed_categories=frozenset({"operations", "read"}),
        max_total_cost=1.5,
        max_calls=2,
    )
    profiles["dual_agent"] = AgentAutonomyProfile(
        "dual_agent",
        AutonomyLevel.HUMAN_APPROVED_EXECUTION,
        "CRITICAL",
        100.0,
    )
    return AutonomyToolExecutor(
        profiles=profiles,
        strict_approval_verification=strict_approval_verification,
    )


def test_blocks_arbitrary_shell_tools_and_command_injection():
    ex = _exec()
    for bad in ("shell", "bash", "powershell", "cmd.exe", "run_shell", "python_exec", "arbitrary_shell_exec"):
        with pytest.raises(AutonomyViolationError) as exc:
            ex.invoke(ToolInvocationRequest("t1", "finance_agent", bad, {}))
        assert exc.value.status_code == 403

    # Command injection inside string arguments is blocked
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(ToolInvocationRequest("t1", "trifecta_agent", "read_document", {"resource_id": "$(whoami)"}))
    assert exc.value.status_code == 403


def test_structural_input_output_schema_validation():
    ex = _exec()
    # Missing required field
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(ToolInvocationRequest("t1", "trifecta_agent", "read_document", {}))
    assert exc.value.status_code == 422

    # Unexpected extra field
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(ToolInvocationRequest("t1", "trifecta_agent", "read_document", {"resource_id": "d1", "evil": "x"}))
    assert exc.value.status_code == 422

    # Non-finite float (NaN / Inf) rejected
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(
            ToolInvocationRequest(
                "t1",
                "finance_agent",
                "transfer_funds",
                {"amount": math.nan, "destination_account": "acct-2"},
                dry_run=True,
            )
        )
    assert exc.value.status_code == 422

    # Enum constraint rejected
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(
            ToolInvocationRequest(
                "t1",
                "cyber_defense_agent",
                "update_ticket",
                {"ticket_id": "T-1", "status": "deleted"},
                dry_run=True,
            )
        )
    assert exc.value.status_code == 422

    # Valid call succeeds and is recorded in hash-chained log
    res = ex.invoke(ToolInvocationRequest("t1", "trifecta_agent", "read_document", {"resource_id": "d1"}))
    assert res["status"] == "EXECUTED"
    assert res["result"]["content"] == "sanitized:d1"
    inv = ex.list_invocations("t1")
    assert len(inv) == 5
    assert [r["status"] for r in inv] == ["DENIED", "DENIED", "DENIED", "DENIED", "EXECUTED"]
    assert ex.verify_audit_chain("t1") is True


def test_blocks_ssrf_metadata_and_filesystem_traversal():
    ex = _exec()

    # Cloud metadata, loopback, IPv6-mapped IPv4, CGNAT, integer IP, hex IP, trailing dot, credentials, disallowed host
    blocked_urls = (
        "http://169.254.169.254/latest/meta-data/",
        "http://169.254.170.2/v2/credentials",
        "http://100.100.100.200/latest/meta-data/",
        "http://metadata.google.internal./computeMetadata/v1/",
        "http://127.0.0.1:8000/",
        "http://[::1]:8000/",
        "http://[::ffff:127.0.0.1]:8000/",
        "http://2130706433/",
        "http://0x7f000001/",
        "http://user:pass@api.example.com/data",
        "https://evil.example.org/x",
        "file:///etc/passwd",
    )
    for url in blocked_urls:
        with pytest.raises(AutonomyViolationError) as exc:
            ex.invoke(ToolInvocationRequest("t1", "trifecta_agent", "fetch_public_api", {"url": url}))
        assert exc.value.status_code == 403, f"Expected 403 for {url}"

    # Allowed public host passes
    ok = ex.invoke(ToolInvocationRequest("t1", "trifecta_agent", "fetch_public_api", {"url": "https://api.example.com/data"}))
    assert ok["status"] == "EXECUTED"

    # Filesystem traversal, encoded traversal, absolute path, prefix confusion blocked
    blocked_paths = (
        "../../etc/passwd",
        "sandbox/docs/%2e%2e/%2e%2e/etc/passwd",
        "/etc/passwd",
        "C:\\Windows\\System32\\config\\sam",
        "sandbox/docs_evil/secret.txt",
        "sandbox/docs/a.txt\x00.png",
    )
    for path in blocked_paths:
        with pytest.raises(AutonomyViolationError) as exc:
            ex.invoke(ToolInvocationRequest("t1", "trifecta_agent", "read_document", {"resource_id": "d1", "path": path}))
        assert exc.value.status_code == 403, f"Expected 403 for {path}"

    # Allowed sandbox path passes
    ok_fs = ex.invoke(ToolInvocationRequest("t1", "trifecta_agent", "read_document", {"resource_id": "d1", "path": "sandbox/docs/a.txt"}))
    assert ok_fs["status"] == "EXECUTED"


def test_resource_and_tenant_boundaries():
    ex = _exec()
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(ToolInvocationRequest("t1", "trifecta_agent", "read_document", {"resource_id": "tenant:t2/secret"}))
    assert exc.value.status_code == 403

    ok = ex.invoke(ToolInvocationRequest("t1", "trifecta_agent", "read_document", {"resource_id": "tenant:t1/doc"}))
    assert ok["status"] == "EXECUTED"


def test_autonomy_levels_bounds_and_full_auto_low_risk_only():
    ex = _exec()

    # READ_ONLY cannot run mutation
    with pytest.raises(AutonomyViolationError):
        ex.invoke(ToolInvocationRequest("t1", "readonly_agent", "update_ticket", {"ticket_id": "T1", "status": "open"}, idempotency_key="ro-1"))

    # DRAFT_ONLY cannot execute real mutation (dry_run is allowed)
    with pytest.raises(AutonomyViolationError):
        ex.invoke(ToolInvocationRequest("t1", "trifecta_agent", "delete_data", {"resource_id": "r1"}))

    # HUMAN_APPROVED_EXECUTION requires human_approval_id even for MEDIUM mutations
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(
            ToolInvocationRequest(
                "t1",
                "dual_agent",
                "update_ticket",
                {"ticket_id": "T1", "status": "closed"},
                idempotency_key="ha-1",
            )
        )
    assert "human_approval_id" in str(exc.value)

    # BOUNDED_AUTOMATIC_EXECUTION enforces category, cumulative budget, and max_calls
    with pytest.raises(AutonomyViolationError):
        ex.invoke(
            ToolInvocationRequest(
                "t1",
                "bounded_agent",
                "transfer_funds",
                {"amount": 1.0, "destination_account": "acct-1"},
                idempotency_key="b-cat",
            )
        )

    ok1 = ex.invoke(
        ToolInvocationRequest(
            "t1",
            "bounded_agent",
            "update_ticket",
            {"ticket_id": "T1", "status": "in_progress"},
            estimated_cost=0.8,
            idempotency_key="b-1",
        )
    )
    assert ok1["status"] == "EXECUTED"

    # Next call exceeds cumulative budget (0.8 + 0.8 > 1.5)
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(
            ToolInvocationRequest(
                "t1",
                "bounded_agent",
                "update_ticket",
                {"ticket_id": "T2", "status": "open"},
                estimated_cost=0.8,
                idempotency_key="b-2",
            )
        )
    assert "budget" in str(exc.value)

    ok2 = ex.invoke(
        ToolInvocationRequest(
            "t1",
            "bounded_agent",
            "update_ticket",
            {"ticket_id": "T2", "status": "open"},
            estimated_cost=0.4,
            idempotency_key="b-3",
        )
    )
    assert ok2["status"] == "EXECUTED"

    # Exceeds max_calls (2)
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(
            ToolInvocationRequest(
                "t1",
                "bounded_agent",
                "update_ticket",
                {"ticket_id": "T3", "status": "open"},
                estimated_cost=0.1,
                idempotency_key="b-4",
            )
        )
    assert exc.value.status_code == 429

    # FULLY_AUTOMATIC_EXECUTION blocked for non-LOW risk actions
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(
            ToolInvocationRequest(
                "t1",
                "full_auto_agent",
                "send_email",
                {"recipient": "a@b.com", "subject": "hi", "body": "test"},
                policy_decision_id="pol_1",
                human_approval_id="apr_1",
                idempotency_key="idem_auto_1",
            )
        )
    assert "LOW risk" in str(exc.value)


def test_timeout_and_memory_limits_enforced():
    contracts = {
        "slow_tool": ToolContract(
            name="slow_tool",
            category="read",
            is_mutation=False,
            risk_level="LOW",
            input_schema={"msg": FieldSpec("str")},
            output_schema={"ok": FieldSpec("bool")},
            limits=ToolLimits(timeout_ms=50, max_memory_mb=1, max_cost=1.0),
        )
    }
    profiles = {"a1": AgentAutonomyProfile("a1", AutonomyLevel.FULLY_AUTOMATIC_EXECUTION, "LOW", 1.0)}
    ex = AutonomyToolExecutor(profiles=profiles, contracts=contracts)

    def _slow_handler(_req):
        time.sleep(0.25)
        return {"ok": True}

    ex.register_handler("slow_tool", _slow_handler)
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(ToolInvocationRequest("t1", "a1", "slow_tool", {"msg": "hi"}))
    assert exc.value.status_code == 504

    # Payload exceeding max_memory_mb (1 MB) rejected with 413
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(ToolInvocationRequest("t1", "a1", "slow_tool", {"msg": "x" * (1024 * 1024 + 100)}))
    assert exc.value.status_code == 413


@pytest.mark.parametrize(
    "tool_name,args",
    [
        ("transfer_funds", {"amount": 25.0, "destination_account": "acct-2"}),
        ("delete_data", {"resource_id": "rec-1"}),
        ("change_permissions", {"principal_id": "u1", "role": "admin", "action": "grant"}),
        ("deploy_production", {"service": "api", "version": "1.2.3"}),
        ("send_email", {"recipient": "a@b.com", "subject": "Notice", "body": "Hello"}),
        ("record_medical_decision", {"patient_id": "p1", "decision": "Approve treatment"}),
        ("issue_legal_decision", {"case_id": "c1", "decision": "Hold contract"}),
        ("approve_financial_decision", {"proposal_id": "fp1", "amount": 500.0}),
        ("update_security_policy", {"policy_id": "pol-1", "version": "2.0"}),
    ],
)
def test_all_high_risk_categories_require_two_controls(tool_name, args):
    ex = _exec()

    # Only policy_decision_id -> blocked
    with pytest.raises(AutonomyViolationError):
        ex.invoke(
            ToolInvocationRequest(
                "t1",
                "dual_agent",
                tool_name,
                args,
                policy_decision_id="pol_only",
                idempotency_key=f"k1-{tool_name}",
            )
        )

    # Whitespace-only second control -> blocked
    with pytest.raises(AutonomyViolationError):
        ex.invoke(
            ToolInvocationRequest(
                "t1",
                "dual_agent",
                tool_name,
                args,
                policy_decision_id="pol_only",
                human_approval_id="   ",
                idempotency_key=f"k2-{tool_name}",
            )
        )

    # Policy + pre-approved workflow -> allowed
    ok = ex.invoke(
        ToolInvocationRequest(
            "t1",
            "dual_agent",
            tool_name,
            args,
            policy_decision_id="pol_ok",
            workflow_id="wf_preapproved",
            idempotency_key=f"k3-{tool_name}",
        )
    )
    assert ok["status"] == "EXECUTED"
    assert ok["requires_dual_control"] is True


def test_strict_approval_verification():
    ex = _exec(strict_approval_verification=True)
    future = time.time() + 300
    ex.register_approval(ApprovalRecord("pol_valid", "policy", "t1", "transfer_funds", future, actor="policy-engine"))
    ex.register_approval(ApprovalRecord("hum_valid", "human", "t1", "transfer_funds", future, actor="alice"))

    # Unregistered approval rejected in strict mode
    with pytest.raises(AutonomyViolationError):
        ex.invoke(
            ToolInvocationRequest(
                "t1",
                "finance_agent",
                "transfer_funds",
                {"amount": 10.0, "destination_account": "acct-2"},
                policy_decision_id="pol_fake",
                human_approval_id="hum_valid",
                idempotency_key="strict-1",
            )
        )

    ok = ex.invoke(
        ToolInvocationRequest(
            "t1",
            "finance_agent",
            "transfer_funds",
            {"amount": 10.0, "destination_account": "acct-2"},
            policy_decision_id="pol_valid",
            human_approval_id="hum_valid",
            idempotency_key="strict-2",
        )
    )
    assert ok["status"] == "EXECUTED"


def test_dual_control_idempotency_conflict_dry_run_and_rollback():
    ex = _exec()

    # Dry-run validates without mutating
    dry = ex.invoke(
        ToolInvocationRequest(
            "t1",
            "finance_agent",
            "transfer_funds",
            {"amount": 25.0, "destination_account": "acct-2"},
            estimated_cost=25.0,
            dry_run=True,
        )
    )
    assert dry["status"] == "DRY_RUN_VALID"
    assert dry["compensating_action"] == "reverse_transfer"

    # Missing idempotency_key (or whitespace) on mutation -> 400
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(
            ToolInvocationRequest(
                "t1",
                "finance_agent",
                "transfer_funds",
                {"amount": 25.0, "destination_account": "acct-2"},
                estimated_cost=25.0,
                policy_decision_id="pol_123",
                human_approval_id="apr_456",
                idempotency_key="   ",
            )
        )
    assert exc.value.status_code == 400

    # Valid dual-control mutation with idempotency key succeeds
    first = ex.invoke(
        ToolInvocationRequest(
            "t1",
            "finance_agent",
            "transfer_funds",
            {"amount": 25.0, "destination_account": "acct-2"},
            estimated_cost=25.0,
            policy_decision_id="pol_123",
            human_approval_id="apr_456",
            idempotency_key="idem_tx_1",
        )
    )
    assert first["status"] == "EXECUTED"

    # Replaying same idempotency_key with same payload returns cached result
    replay = ex.invoke(
        ToolInvocationRequest(
            "t1",
            "finance_agent",
            "transfer_funds",
            {"amount": 25.0, "destination_account": "acct-2"},
            estimated_cost=25.0,
            policy_decision_id="pol_123",
            human_approval_id="apr_456",
            idempotency_key="idem_tx_1",
        )
    )
    assert replay.get("idempotent_replay") is True
    assert replay["invocation_id"] == first["invocation_id"]

    # Reusing same idempotency_key with DIFFERENT arguments -> 409 Conflict
    with pytest.raises(AutonomyViolationError) as exc:
        ex.invoke(
            ToolInvocationRequest(
                "t1",
                "finance_agent",
                "transfer_funds",
                {"amount": 99.0, "destination_account": "acct-9"},
                estimated_cost=25.0,
                policy_decision_id="pol_123",
                human_approval_id="apr_456",
                idempotency_key="idem_tx_1",
            )
        )
    assert exc.value.status_code == 409

    # Rollback executes compensating action & records audit entry
    rb = ex.rollback("t1", first["invocation_id"])
    assert rb["rolled_back"] is True
    assert rb["compensating_action"] == "reverse_transfer"

    # Double rollback rejected with 409
    with pytest.raises(AutonomyViolationError) as exc:
        ex.rollback("t1", first["invocation_id"])
    assert exc.value.status_code == 409

    # Dry-run invocation cannot be rolled back
    with pytest.raises(AutonomyViolationError) as exc:
        ex.rollback("t1", dry["invocation_id"])
    assert exc.value.status_code == 400

    assert ex.verify_audit_chain("t1") is True


def test_mcp_gateway_blocks_ssrf_without_local_bypass():
    MCPGateway = _load_mcp_gateway()
    gw = MCPGateway(tool_registry={"local_fetch": {"required_integrity": "LOW", "max_secrecy_clearance": "PUBLIC"}})
    resp = gw.process_mcp_message(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": "local_fetch", "arguments": {"url": "http://localhost:8000/secret"}},
        },
        agent_id="a1",
        agent_integrity="HIGH",
        agent_secrecy="PUBLIC",
    )
    assert "error" in resp
    assert "SSRF" in resp["error"]["message"]


def test_tool_gateway_api_exposes_verify_and_approvals():
    os.environ["WALMERKLX_ENV"] = "development"
    os.environ["WALMERKLX_AUTH_SECRET"] = "test-secret-key-at-least-32-characters-long"
    import importlib.util

    spec = importlib.util.spec_from_file_location("tool_gw_main_test", os.path.join(TOOL_GW_DIR, "main.py"))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["tool_gw_main_test"] = mod
    spec.loader.exec_module(mod)
    client = TestClient(mod.app)

    token = create_signed_token(sub="ops", tenant_id="t-api", scopes=("read", "tools:invoke", "policy:write"))
    hdrs = {"Authorization": f"Bearer {token}"}

    r_prof = client.get("/v1/autonomy/profiles", headers=hdrs)
    assert r_prof.status_code == 200
    assert "cyber_defense_agent" in r_prof.json()["profiles"]

    r_inv = client.post(
        "/v1/tools/invoke",
        headers=hdrs,
        json={"tenant_id": "t-api", "agent_id": "trifecta_agent", "tool_name": "read_document", "arguments": {"resource_id": "d1"}},
    )
    assert r_inv.status_code == 200
    inv_id = r_inv.json()["invocation_id"]

    r_single = client.get(f"/v1/tools/invocations/t-api/{inv_id}", headers=hdrs)
    assert r_single.status_code == 200
    assert r_single.json()["invocation_id"] == inv_id

    r_verify = client.get("/v1/tools/invocations/t-api/verify", headers=hdrs)
    assert r_verify.status_code == 200
    assert r_verify.json()["valid"] is True
    assert r_verify.json()["events_checked"] >= 1
