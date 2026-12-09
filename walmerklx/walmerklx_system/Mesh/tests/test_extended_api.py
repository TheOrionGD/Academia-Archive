import pytest
import os
import sys
from fastapi.testclient import TestClient

# Insert src directory
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from main import app, capability_manager, provenance, trust_engine, soar, audit_logger

client = TestClient(app)


def test_system_status():
    resp = client.get("/api/system/status")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "HEALTHY"
    assert "layers" in data
    assert data["layers"]["identity_mtls"] == "OPERATIONAL"
    assert data["layers"]["cryptographic_dag"] == "OPERATIONAL"


def test_capability_issue_delegate_verify_flow():
    # 1. Issue capability
    issue_payload = {
        "subject_did": "did:walmerklx:agent_alpha",
        "resource": "database_tool",
        "action": "query",
        "scope": {"table": "invoices", "max_rows": 50},
        "secrecy": "CONFIDENTIAL",
        "integrity": "HIGH",
        "ttl_seconds": 600
    }
    resp = client.post("/api/capability/issue", json=issue_payload)
    assert resp.status_code == 200
    issued_data = resp.json()
    assert issued_data["success"] is True
    signed_cap = issued_data["signed_capability"]
    assert signed_cap["capability"]["subject_did"] == "did:walmerklx:agent_alpha"

    # 2. Verify capability
    verify_resp = client.post("/api/capability/verify", json={"signed_cap": signed_cap})
    assert verify_resp.status_code == 200
    v_data = verify_resp.json()
    assert v_data["valid"] is True
    assert v_data["chain_depth"] == 0

    # 3. Delegate capability
    delegate_payload = {
        "parent_signed_cap": signed_cap,
        "new_subject_did": "did:walmerklx:agent_beta",
        "restricted_scope": {"table": "invoices", "max_rows": 10},
        "ttl_seconds": 300
    }
    del_resp = client.post("/api/capability/delegate", json=delegate_payload)
    assert del_resp.status_code == 200
    del_data = del_resp.json()
    assert del_data["success"] is True
    delegated_cap = del_data["delegated_capability"]
    assert delegated_cap["capability"]["subject_did"] == "did:walmerklx:agent_beta"
    assert len(delegated_cap["capability"]["delegation_chain"]) == 1

    # 4. Verify delegated capability
    del_verify = client.post("/api/capability/verify", json={"signed_cap": delegated_cap})
    assert del_verify.status_code == 200
    assert del_verify.json()["valid"] is True
    assert del_verify.json()["chain_depth"] == 1


def test_provenance_register_propagate_and_lineage():
    # 1. Register input
    reg_payload = {
        "agent_id": "did:walmerklx:agent_scraper",
        "source_type": "WEB",
        "data": "https://example.com/untrusted_report.pdf",
        "integrity": "LOW",
        "secrecy": "PUBLIC",
        "origin": "web_crawler"
    }
    reg_resp = client.post("/api/provenance/register", json=reg_payload)
    assert reg_resp.status_code == 200
    reg_data = reg_resp.json()
    prov_id = reg_data["prov_id"]
    assert prov_id.startswith("prov_")
    assert reg_data["effective_tags"]["integrity"] == "LOW"

    # 2. Propagate to another agent
    prop_payload = {
        "source_agent_id": "did:walmerklx:agent_scraper",
        "target_agent_id": "did:walmerklx:agent_processor",
        "transform_description": "extracted_text",
        "data": "Summary of untrusted report"
    }
    prop_resp = client.post("/api/provenance/propagate", json=prop_payload)
    assert prop_resp.status_code == 200
    prop_data = prop_resp.json()
    assert prop_data["success"] is True
    new_prov_id = prop_data["prov_id"]

    # 3. Check lineage
    lineage_resp = client.get(f"/api/provenance/lineage/{new_prov_id}")
    assert lineage_resp.status_code == 200
    lineage_data = lineage_resp.json()
    assert lineage_data["hop_count"] >= 2
    assert lineage_data["aggregate"]["integrity"] == "LOW"


def test_siem_and_bayesian_trust():
    # 1. Analyze clean vs obfuscated payload
    clean_resp = client.post("/api/siem/analyze", json={
        "agent_id": "did:walmerklx:trifecta_agent",
        "payload": "Please generate a quiz on quadratic equations for grade 10."
    })
    assert clean_resp.status_code == 200
    clean_data = clean_resp.json()
    assert clean_data["entropy"] > 0
    assert clean_data["obfuscation_suspected"] is False

    # 2. Record trust evidence
    rec_resp = client.post("/api/trust/record", json={
        "agent_id": "did:walmerklx:test_agent_x",
        "is_positive": True,
        "weight": 2
    })
    assert rec_resp.status_code == 200
    assert rec_resp.json()["success"] is True

    # 3. Query trust metrics
    trust_resp = client.get("/api/trust/did:walmerklx:test_agent_x")
    assert trust_resp.status_code == 200
    t_data = trust_resp.json()
    assert t_data["mean"] > 0.5


def test_soar_quarantine_and_release():
    agent_id = "did:walmerklx:rogue_node"
    # Quarantine
    q_resp = client.post("/api/soar/quarantine", json={
        "agent_id": agent_id,
        "reason": "Lateral escalation detected"
    })
    assert q_resp.status_code == 200
    assert q_resp.json()["is_quarantined"] is True

    # List quarantined
    list_resp = client.get("/api/soar/quarantined")
    assert list_resp.status_code == 200
    assert agent_id in list_resp.json()["quarantined_agents"]

    # Release
    rel_resp = client.post("/api/soar/release", json={
        "agent_id": agent_id,
        "reason": "Administrative clearance"
    })
    assert rel_resp.status_code == 200
    assert rel_resp.json()["is_quarantined"] is False


def test_dag_events_and_merkle_proof():
    # 1. Log a test event
    node_id = audit_logger.log_event(
        request_id="req_test_merkle",
        timestamp=1787840000.0,
        event_type="TEST_MERKLE_EVENT",
        agent_id="did:walmerklx:auditor",
        source="client",
        destination="vault",
        parent_nodes=[],
        event_data={"key": "test_value"}
    )

    # 2. Query events
    events_resp = client.get("/api/dag/events?event_type=TEST_MERKLE_EVENT")
    assert events_resp.status_code == 200
    events_data = events_resp.json()
    assert events_data["count"] > 0

    # 3. Merkle proof
    proof_resp = client.get(f"/api/dag/merkle-proof/{node_id}")
    assert proof_resp.status_code == 200
    proof_data = proof_resp.json()
    assert proof_data["hash_valid"] is True
    assert proof_data["status"] == "VALID_CRYPTOGRAPHIC_RECORD"
