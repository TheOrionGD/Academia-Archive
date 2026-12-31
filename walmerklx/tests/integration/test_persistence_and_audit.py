"""Integration tests for SQLite persistence and end-to-end cryptographic audit verification."""

from __future__ import annotations

import os
import sqlite3

import pytest

from audit.ledger import AuditLedger

pytestmark = pytest.mark.integration


def test_audit_ledger_persists_across_reopen_and_verifies_chain(temp_workspace):
    db_path = os.path.join(temp_workspace, "audit.db")
    ledger1 = AuditLedger(db_path=db_path)

    e1 = ledger1.append_event(
        tenant_id="tenant-alpha",
        event_type="REQUEST_RECEIVED",
        agent_id="gateway",
        actor="alice",
        request_id="req-100",
        summary="Inbound request",
    )
    e2 = ledger1.append_event(
        tenant_id="tenant-alpha",
        event_type="POLICY_ALLOW",
        agent_id="policy",
        actor="alice",
        request_id="req-100",
        parent_nodes=[e1["event_id"]],
        policy_decision="ALLOW",
    )
    batch = ledger1.seal_and_anchor_batch(tenant_id="tenant-alpha")
    assert batch["event_count"] == 2

    # Reopen from disk in a brand-new AuditLedger instance
    ledger2 = AuditLedger(db_path=db_path)
    events = ledger2.list_events("tenant-alpha")
    assert len(events) == 2
    assert events[1]["parent_nodes"] == [e1["event_id"]]

    report = ledger2.verify_tenant("tenant-alpha", verify_anchors=True)
    assert report["valid"] is True
    assert report["events_checked"] == 2
    assert report["batches_checked"] == 1
    assert report["anchors_checked"] == 1

    # DB-level triggers must block UPDATE and DELETE (append-only persistence)
    conn = sqlite3.connect(db_path)
    try:
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            conn.execute("UPDATE audit_events SET summary = 'tampered' WHERE event_id = ?", (e2["event_id"],))
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            conn.execute("DELETE FROM audit_events WHERE event_id = ?", (e1["event_id"],))
    finally:
        conn.close()


def test_audit_service_end_to_end_verification_and_tenant_isolation(service_clients, auth_header_factory):
    audit = service_clients["walmerklx-audit"]
    alpha = auth_header_factory(tenant_id="tenant-alpha", scopes=("audit:write", "read"))
    beta = auth_header_factory(tenant_id="tenant-beta", scopes=("read",))

    post_res = audit.post(
        "/v1/events",
        headers=alpha,
        json={"tenant_id": "tenant-alpha", "event_type": "TOOL_ALLOW", "agent_id": "a1"},
    )
    assert post_res.status_code == 200

    verify = audit.get("/v1/verify/tenant-alpha", headers=alpha)
    assert verify.status_code == 200
    assert verify.json()["valid"] is True

    assert audit.get("/v1/events/tenant-alpha", headers=beta).status_code == 403
    assert audit.get("/v1/verify/tenant-alpha", headers=beta).status_code == 403
