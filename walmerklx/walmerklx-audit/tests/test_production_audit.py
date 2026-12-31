"""Comprehensive verification suite for the production-grade Walmerklx audit system."""

from __future__ import annotations

import importlib.util
import json
import os
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

SERVICE_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = SERVICE_ROOT.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(SERVICE_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVICE_ROOT))

from audit.clock_sync import ClockSyncChecker
from audit.exporters import export_events
from audit.ledger import AuditLedger
from audit.merkle import build_merkle_proof, compute_merkle_root, verify_merkle_proof
from audit.signing import Ed25519BatchSigner, verify_batch_signature
from audit.storage import FileSystemAnchorSink, LocalWORMObjectStore
from walmerklx_platform.common.auth import create_signed_token


def _auth(tenant_id: str, scopes: tuple[str, ...], sub: str = "svc-user", roles: tuple[str, ...] = ("operator",)):
    token = create_signed_token(sub=sub, tenant_id=tenant_id, roles=roles, scopes=scopes, ttl_seconds=300)
    return {"Authorization": f"Bearer {token}"}


def _make_ledger(tmp_path: Path) -> AuditLedger:
    return AuditLedger(
        db_path=str(tmp_path / "audit.db"),
        anchor_sink=FileSystemAnchorSink(str(tmp_path / "external_anchors")),
        worm_store=LocalWORMObjectStore(str(tmp_path / "worm_store")),
        signer=Ed25519BatchSigner(key_path=str(tmp_path / "signing.pem")),
    )


def test_append_only_triggers_and_readonly_reader(tmp_path: Path):
    ledger = _make_ledger(tmp_path)
    ev = ledger.append_event(
        tenant_id="tenant-a",
        event_type="POLICY_ALLOW",
        agent_id="agent-1",
        actor="user-1",
        summary="Allowed read",
    )

    # Raw SQL UPDATE and DELETE must be rejected by DB triggers.
    conn = sqlite3.connect(ledger.db_path)
    try:
        with pytest.raises(sqlite3.IntegrityError, match="UPDATE prohibited"):
            conn.execute("UPDATE audit_events SET summary = 'tampered' WHERE event_id = ?", (ev["event_id"],))
        with pytest.raises(sqlite3.IntegrityError, match="DELETE prohibited"):
            conn.execute("DELETE FROM audit_events WHERE event_id = ?", (ev["event_id"],))
    finally:
        conn.close()

    # Reader connection must physically reject mutations.
    ro = ledger._connect_reader()
    try:
        with pytest.raises(sqlite3.OperationalError):
            ro.execute("DELETE FROM audit_events")
    finally:
        ro.close()


def test_merkle_tree_proofs_and_ed25519_signing():
    leaves = [f"{i:064x}" for i in range(1, 6)]
    root = compute_merkle_root(leaves)
    for idx, leaf in enumerate(leaves):
        proof = build_merkle_proof(leaves, idx)
        assert verify_merkle_proof(leaf, proof, root) is True
        assert verify_merkle_proof("f" * 64, proof, root) is False

    signer = Ed25519BatchSigner()
    manifest = {"batch_id": "b1", "merkle_root": root, "event_count": len(leaves)}
    env = signer.sign(manifest)
    assert env.algorithm == "Ed25519"
    assert verify_batch_signature(manifest, env.signature_b64, env.public_key_pem) is True
    assert verify_batch_signature({**manifest, "event_count": 99}, env.signature_b64, env.public_key_pem) is False


def test_batch_sealing_external_anchoring_worm_and_tamper_detection(tmp_path: Path):
    ledger = _make_ledger(tmp_path)
    e1 = ledger.append_event(
        tenant_id="tenant-a",
        request_id="req-1",
        event_type="REQUEST_START",
        agent_id="agent-1",
        actor="alice",
        policy_id="pol-1",
        policy_decision="ALLOW",
    )
    e2 = ledger.append_event(
        tenant_id="tenant-a",
        request_id="req-1",
        event_type="TOOL_CALL",
        agent_id="agent-1",
        actor="alice",
        parent_nodes=[e1["event_id"]],
        tools_called=[{"name": "search_docs", "status": "ok"}],
    )
    batch = ledger.seal_and_anchor_batch(tenant_id="tenant-a")
    assert batch["event_count"] == 2
    assert batch["signature_alg"] == "Ed25519"
    assert os.path.exists(batch["anchor"]["external_ref"])

    # WORM object is locked against overwrite and delete.
    worm_key = batch["worm"]["object_key"]
    assert batch["worm"]["s3_object_lock_headers"]["x-amz-object-lock-mode"] == "COMPLIANCE"
    with pytest.raises(FileExistsError):
        ledger.worm_store.put_object(worm_key, b"overwrite")
    with pytest.raises(PermissionError):
        ledger.worm_store.delete_object(worm_key)

    # Merkle inclusion proof verifies.
    proof = ledger.get_merkle_proof_for_event("tenant-a", e2["event_id"])
    assert proof["verified"] is True

    # Full verification passes.
    ok = ledger.verify_tenant("tenant-a", verify_anchors=True)
    assert ok["valid"] is True
    assert ok["batches_checked"] == 1
    assert ok["anchors_checked"] == 1

    # Tampering the external anchor file causes verification to fail.
    anchor_file = Path(batch["anchor"]["external_ref"])
    os.chmod(anchor_file, 0o644)
    anchor_file.write_text('{"tampered":true}', encoding="utf-8")
    broken = ledger.verify_tenant("tenant-a", verify_anchors=True)
    assert broken["valid"] is False
    assert broken["reason"] == "external_anchor_verification_failed"


def test_db_tamper_detected_when_trigger_bypassed(tmp_path: Path):
    ledger = _make_ledger(tmp_path)
    ev = ledger.append_event(tenant_id="t1", event_type="DECISION", agent_id="a1", actor="u1", summary="original")
    assert ledger.verify_tenant("t1")["valid"] is True

    # Simulate privileged attacker dropping trigger to mutate row.
    conn = sqlite3.connect(ledger.db_path)
    conn.execute("DROP TRIGGER trg_audit_events_no_update")
    conn.execute("UPDATE audit_events SET summary = 'forged' WHERE event_id = ?", (ev["event_id"],))
    conn.commit()
    conn.close()

    res = ledger.verify_tenant("t1")
    assert res["valid"] is False
    assert res["reason"] == "hash_mismatch"


def test_clock_sync_checker_detects_backward_jump():
    checker = ClockSyncChecker(max_skew_ms=1000, warn_skew_ms=250)
    healthy = checker.check(last_event_timestamp=time.time() - 1.0)
    assert healthy.status == "SYNCED"
    assert healthy.healthy is True

    skewed = checker.check(last_event_timestamp=time.time() + 10.0)
    assert skewed.status == "DRIFT_CRITICAL"
    assert skewed.healthy is False
    assert skewed.backward_jump_ms > 1000


def test_siem_exports_all_formats(tmp_path: Path):
    ledger = _make_ledger(tmp_path)
    ev = ledger.append_event(
        tenant_id="tenant-x",
        request_id="req-99",
        event_type="POLICY_DENY",
        agent_id="finance-agent",
        actor="bob",
        action="wire_transfer",
        summary="Blocked high-value transfer | policy check",
        policy_id="pol-fin-01",
        policy_decision="DENY",
        model={"provider": "google", "model_id": "gemini-2.5-flash"},
        tools_called=[{"name": "bank_api"}],
        outcome={"status": "DENIED", "http_status": 403},
    )
    media, jsonl = export_events([ev], "jsonl")
    assert media == "application/x-ndjson"
    assert json.loads(jsonl)["policy_decision"] == "DENY"

    _, cef = export_events([ev], "cef")
    assert cef.startswith("CEF:0|Walmerklx|AuditLedger|2.0|POLICY_DENY|")
    assert "cs3=pol-fin-01" in cef

    _, leef = export_events([ev], "leef")
    assert leef.startswith("LEEF:2.0|Walmerklx|AuditLedger|2.0|POLICY_DENY|")
    assert "policyDecision=DENY" in leef

    _, ocsf = export_events([ev], "ocsf")
    parsed_ocsf = json.loads(ocsf)
    assert parsed_ocsf["class_uid"] == 6003
    assert parsed_ocsf["unmapped"]["policy_id"] == "pol-fin-01"

    _, syslog = export_events([ev], "syslog")
    assert syslog.startswith("<") and "[walmerklx@58492 " in syslog


def test_retention_legal_hold_and_worm_hold(tmp_path: Path):
    ledger = _make_ledger(tmp_path)
    ev = ledger.append_event(tenant_id="tenant-r", request_id="req-r1", event_type="QUERY", agent_id="a1", actor="u1")
    policy = ledger.set_retention_policy(
        tenant_id="tenant-r", retention_days=365, mode="GOVERNANCE", updated_by="compliance-officer"
    )
    assert policy["retention_days"] == 365
    assert policy["mode"] == "GOVERNANCE"

    hold = ledger.create_legal_hold(
        tenant_id="tenant-r",
        reason="SEC subpoena 2026",
        case_ref="CASE-42",
        scope_type="request_id",
        scope_value="req-r1",
        created_by="legal-counsel",
    )
    eval_active = ledger.evaluate_retention("tenant-r")
    assert eval_active["active_legal_holds"] == 1
    assert eval_active["blocked_by_legal_hold"] == 1
    assert eval_active["in_ledger_deletion_allowed"] is False

    released = ledger.release_legal_hold(
        tenant_id="tenant-r", hold_id=hold["hold_id"], actor="legal-counsel", reason="Closed"
    )
    assert released["active"] is False
    assert ledger.verify_tenant("tenant-r")["valid"] is True

    # Ensure legal hold blocks WORM deletion even under GOVERNANCE bypass.
    key = "tenants/tenant-r/obj.json"
    ledger.worm_store.put_object(key, b"{}", retention_days=1, retention_mode="GOVERNANCE", legal_hold=True)
    with pytest.raises(PermissionError, match="legal hold"):
        ledger.worm_store.delete_object(key, force_governance_bypass=True)


def test_verify_audit_cli_pass_and_fail(tmp_path: Path):
    ledger = _make_ledger(tmp_path)
    ev = ledger.append_event(tenant_id="cli-t", event_type="BOOT", agent_id="a1", actor="sys")
    ledger.seal_and_anchor_batch(tenant_id="cli-t")

    cli = str(SERVICE_ROOT / "scripts" / "verify_audit.py")
    anchor_dir = str(tmp_path / "external_anchors")
    ok_proc = subprocess.run(
        [sys.executable, cli, "--db-path", ledger.db_path, "--anchor-dir", anchor_dir, "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert ok_proc.returncode == 0, ok_proc.stdout + ok_proc.stderr
    assert json.loads(ok_proc.stdout)["valid"] is True

    conn = sqlite3.connect(ledger.db_path)
    conn.execute("DROP TRIGGER trg_audit_events_no_update")
    conn.execute("UPDATE audit_events SET event_type = 'HACKED' WHERE event_id = ?", (ev["event_id"],))
    conn.commit()
    conn.close()

    fail_proc = subprocess.run(
        [sys.executable, cli, "--db-path", ledger.db_path, "--anchor-dir", anchor_dir, "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert fail_proc.returncode == 1
    assert json.loads(fail_proc.stdout)["valid"] is False


def test_api_permissions_no_mutation_methods_and_9_question_trace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("WALMERKLX_ENV", "development")
    monkeypatch.setenv("WALMERKLX_AUTH_SECRET", "test-secret-key-at-least-32-characters-long")
    monkeypatch.setenv("WALMERKLX_AUDIT_DB_PATH", str(tmp_path / "api_audit.db"))
    monkeypatch.setenv("WALMERKLX_AUDIT_ANCHOR_DIR", str(tmp_path / "api_anchors"))
    monkeypatch.setenv("WALMERKLX_AUDIT_WORM_DIR", str(tmp_path / "api_worm"))

    spec = importlib.util.spec_from_file_location("audit_main_test", str(SERVICE_ROOT / "main.py"))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["audit_main_test"] = mod
    spec.loader.exec_module(mod)
    client = TestClient(mod.app)

    writer = _auth("tenant-alpha", ("audit:write",), sub="gateway-writer")
    reader = _auth("tenant-alpha", ("audit:read",), sub="sec-analyst")
    exporter = _auth("tenant-alpha", ("audit:export",), sub="siem-exporter")
    sealer = _auth("tenant-alpha", ("audit:seal",), sub="audit-sealer")
    retention_mgr = _auth("tenant-alpha", ("audit:retention",), sub="compliance-mgr")
    other_tenant = _auth("tenant-beta", ("audit:read", "audit:export", "audit:write"), sub="evil")

    # Separate permissions: writer cannot read/export/seal/retention; reader cannot write/seal/export.
    r_write = client.post(
        "/v1/events",
        headers=writer,
        json={
            "tenant_id": "tenant-alpha",
            "request_id": "req-forensic-1",
            "event_type": "MODEL_AND_TOOL_EXEC",
            "action": "summarize_customer_report",
            "summary": "Agent summarized Q4 customer report after human approval",
            "agent_id": "analyst-agent",
            "agent_role": "financial-analyst",
            "initiator": {"user_id": "alice@corp.local", "role": "vp-finance"},
            "policy_id": "pol-data-access-v3",
            "policy_version": "3.2",
            "policy_decision": "ALLOW",
            "policy_reason": "Approved ticket INC-9001",
            "tools_called": [{"name": "fetch_q4_report", "status": "ok"}],
            "model": {"provider": "google", "model_id": "gemini-2.5-flash", "tokens": 412},
            "data_exposed": {"classification": "CONFIDENTIAL", "fields": ["revenue_total"], "pii_detected": False},
            "human_approval": {"required": True, "approved": True, "approver_id": "ciso@corp.local", "ticket": "INC-9001"},
            "outcome": {"status": "SUCCEEDED", "http_status": 200},
        },
    )
    assert r_write.status_code == 200
    assert client.get("/v1/events/tenant-alpha", headers=writer).status_code == 403
    assert client.get("/v1/export/tenant-alpha?format=cef", headers=reader).status_code == 403
    assert client.post("/v1/batches/tenant-alpha/seal", headers=reader).status_code == 403
    assert client.post("/v1/events", headers=reader, json={"tenant_id": "tenant-alpha", "event_type": "X", "agent_id": "a"}).status_code == 403
    assert client.post("/v1/legal-holds/tenant-alpha", headers=writer, json={"reason": "no"}).status_code == 403

    # Tenant isolation fails closed.
    assert client.get("/v1/events/tenant-alpha", headers=other_tenant).status_code == 403
    assert client.get("/v1/export/tenant-alpha?format=jsonl", headers=other_tenant).status_code == 403
    assert client.get("/v1/trace/tenant-alpha/req-forensic-1", headers=other_tenant).status_code == 403

    # No application-level PUT/PATCH/DELETE endpoints exist.
    assert client.delete("/v1/events/tenant-alpha", headers=writer).status_code == 405
    assert client.put("/v1/events/tenant-alpha", headers=writer, json={}).status_code == 405
    assert client.patch("/v1/events/tenant-alpha", headers=writer, json={}).status_code == 405

    # 9-question forensic trace answers every single question.
    trace = client.get("/v1/trace/tenant-alpha/req-forensic-1", headers=reader)
    assert trace.status_code == 200
    ans = trace.json()["answers"]
    assert ans["what_happened"][0]["action"] == "summarize_customer_report"
    assert ans["who_initiated_it"]["user_id"] == "alice@corp.local"
    assert ans["which_agent_acted"] == ["analyst-agent"]
    assert ans["which_policy_allowed_it"][0]["policy_id"] == "pol-data-access-v3"
    assert ans["which_tools_were_called"][0]["name"] == "fetch_q4_report"
    assert ans["which_model_responded"][0]["model_id"] == "gemini-2.5-flash"
    assert ans["what_data_was_exposed"][0]["classification"] == "CONFIDENTIAL"
    assert ans["what_human_approved_it"][0]["approver_id"] == "ciso@corp.local"
    assert ans["what_was_the_final_outcome"]["status"] == "SUCCEEDED"

    # Seal, export, retention, clock status, and verify.
    seal = client.post("/v1/batches/tenant-alpha/seal", headers=sealer)
    assert seal.status_code == 200
    assert seal.json()["signature_alg"] == "Ed25519"

    exp = client.get("/v1/export/tenant-alpha?format=ocsf", headers=exporter)
    assert exp.status_code == 200
    assert '"class_uid":6003' in exp.text

    hold = client.post("/v1/legal-holds/tenant-alpha", headers=retention_mgr, json={"reason": "Audit review"})
    assert hold.status_code == 200

    clock = client.get("/v1/clock/status", headers=reader)
    assert clock.status_code == 200
    assert clock.json()["healthy"] is True

    ver = client.get("/v1/verify/tenant-alpha", headers=reader)
    assert ver.status_code == 200
    assert ver.json()["valid"] is True
    assert ver.json()["batches_checked"] == 1
    assert ver.json()["anchors_checked"] == 1
