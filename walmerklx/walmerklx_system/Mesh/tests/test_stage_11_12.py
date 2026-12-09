import os
import sys
import tempfile
import sqlite3
import pytest
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from audit.dag_logger import DAGLogger
from audit.verifier import DAGVerifier
from security.provenance import ProvenanceTracker

@pytest.fixture()
def audit_db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    try:
        if os.path.exists(path):
            os.remove(path)
    except PermissionError:
        pass

@pytest.fixture()
def prov_db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    try:
        if os.path.exists(path):
            os.remove(path)
    except PermissionError:
        pass


def test_dag_logger_and_verifier(audit_db):
    logger = DAGLogger(db_path=audit_db)
    verifier = DAGVerifier(db_path=audit_db)

    # 1. Log events
    req_id = "req_123"
    node1 = logger.log_event(
        request_id=req_id,
        timestamp=time.time(),
        event_type="IDENTITY_VERIFIED",
        agent_id="agent_a",
        source="client",
        destination="agent_a",
        parent_nodes=[],
        event_data={"status": "valid"}
    )
    
    node2 = logger.log_event(
        request_id=req_id,
        timestamp=time.time(),
        event_type="INTERCEPT_DECISION",
        agent_id="agent_a",
        source="client",
        destination="agent_a",
        parent_nodes=[node1],
        event_data={"decision": "ALLOW", "reason": "Authorized"}
    )

    # Verify nodes individually
    assert verifier.verify_node(node1) is True
    assert verifier.verify_node(node2) is True

    # Verify entire DAG
    report = verifier.verify_dag()
    assert report["total"] == 2
    assert report["valid"] == 2
    assert report["invalid"] == 0
    assert report["integrity"] == "INTACT"

    # Trace request
    trace = verifier.trace_request(req_id)
    assert len(trace) == 2
    assert trace[0]["node_id"] == node1
    assert trace[1]["node_id"] == node2
    
    # Forensic attack trace
    attack_trace = verifier.trace_attack(req_id)
    assert attack_trace["found"] is True
    assert attack_trace["final_decision"] == "ALLOW"
    assert attack_trace["dag_integrity"] is True


def test_trace_provenance(audit_db, prov_db):
    logger = DAGLogger(db_path=audit_db)
    verifier = DAGVerifier(db_path=audit_db, provenance_db_path=prov_db)
    tracker = ProvenanceTracker(db_path=prov_db)

    # Register provenance lineage
    prov_id_1 = tracker.register_input(
        agent_id="agent_a",
        source_type="USER",
        data="hello",
        integrity="HIGH",
        secrecy="PUBLIC"
    )

    prov_id_2 = tracker.register_input(
        agent_id="agent_b",
        source_type="AGENT",
        data="hello transformed",
        integrity="HIGH",
        secrecy="PUBLIC",
        parent_records=[prov_id_1]
    )

    # Log PROVENANCE_REGISTERED event in audit log
    req_id = "req_provenance_test"
    logger.log_event(
        request_id=req_id,
        timestamp=time.time(),
        event_type="PROVENANCE_REGISTERED",
        agent_id="agent_b",
        source="agent_a",
        destination="agent_b",
        parent_nodes=[],
        event_data={"prov_id": prov_id_2}
    )

    # Trace provenance lineage via DAGVerifier
    lineage = verifier.trace_provenance(req_id)
    assert len(lineage) == 2
    assert lineage[0]["prov_id"] == prov_id_1
    assert lineage[1]["prov_id"] == prov_id_2


def test_tamper_detection(audit_db):
    logger = DAGLogger(db_path=audit_db)
    verifier = DAGVerifier(db_path=audit_db)

    node_id = logger.log_event(
        request_id="req_tamper",
        timestamp=time.time(),
        event_type="IDENTITY_VERIFIED",
        agent_id="agent_t",
        source="client",
        destination="agent_t",
        parent_nodes=[],
        event_data={"role": "user"}
    )

    # Run tamper test method
    res = verifier.tamper_test(node_id)
    assert res["node_id"] == node_id
    assert res["before_tamper_valid"] is True
    assert res["after_tamper_valid"] is False
    assert res["tamper_detected"] is True

    # Entire DAG should now report TAMPERED
    report = verifier.verify_dag()
    assert report["integrity"] == "TAMPERED"
    assert report["invalid"] == 1
    assert node_id in report["invalid_nodes"]
