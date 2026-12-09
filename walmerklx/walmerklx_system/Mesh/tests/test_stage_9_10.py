import os
import sys
import tempfile
import sqlite3
import pytest
import time

# Ensure the src package is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from wasm_sandbox.runner import WasmSandbox
from mesh.identity import IdentityManager, PeerRegistry
from mesh.cert_manager import CertManager
from mesh.capability import CapabilityManager
from security.provenance import ProvenanceTracker
from soar.response import SOAROrchestrator

WASM_DIR = os.path.join(os.path.dirname(__file__), "..", "wasm_modules")
BENIGN_WASM = os.path.join(WASM_DIR, "benign_math.wasm")
INFINITE_LOOP_WASM = os.path.join(WASM_DIR, "infinite_loop.wasm")


@pytest.fixture()
def db_path():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    try:
        if os.path.exists(path):
            os.remove(path)
    except PermissionError:
        pass


# --------------------------------------------------------------------------
# Stage 9 — Wasm Sandbox Runner Tests
# --------------------------------------------------------------------------

def test_wasm_sandbox_lifecycle(tmp_path):
    sb = WasmSandbox()
    
    # Compile a custom WAT module to ensure it has matching configuration
    import wasmtime
    wat = """
    (module
      (func (export "add") (param i32 i32) (result i32)
        local.get 0
        local.get 1
        i32.add)
    )
    """
    wasm_file = os.path.join(tmp_path, "custom_math.wasm")
    with open(wasm_file, "wb") as f:
        f.write(wasmtime.wat2wasm(wat))
        
    res = sb.execute_tool(wasm_file, "add", [3, 5])
    assert res["success"] is True
    assert res["result"] == 8
    assert "execution_id" in res
    assert res["status"] == "complete"
    assert res["start"] <= res["end"]
    assert res["termination_reason"] is None
    assert res["execution_time_ms"] >= 0


def test_wasm_sandbox_timeout(tmp_path):
    sb = WasmSandbox()
    
    # Compile custom loop in WAT to guarantee epoch interruption support
    import wasmtime
    wat = """
    (module
      (func (export "run_forever")
        (loop
          br 0)
      )
    )
    """
    wasm_file = os.path.join(tmp_path, "loop.wasm")
    with open(wasm_file, "wb") as f:
        f.write(wasmtime.wat2wasm(wat))
        
    res = sb.execute_tool(wasm_file, "run_forever", [], timeout_seconds=0.05)
    assert res["success"] is False
    assert res["status"] == "terminated"
    assert "Wasm Trap" in res["error"] or "epoch" in res["error"] or "interruption" in res["error"]
    assert res["termination_reason"] is not None


# --------------------------------------------------------------------------
# Stage 10 — SOAR & Capability Revocation Tests
# --------------------------------------------------------------------------

def test_capability_revocation_db_persistence(tmp_path, db_path):
    cert_dir = os.path.join(tmp_path, "certs")
    cm = CertManager(cert_dir=cert_dir)
    id_mgr = IdentityManager("TestAgent", cm, cert_dir=cert_dir)
    registry = PeerRegistry(cm)
    cap_mgr = CapabilityManager(id_mgr, registry, db_path=db_path)

    # Issue a capability
    cap = cap_mgr.issue_capability(
        subject_did="did:walmerklx:test_agent",
        resource="tool_a",
        action="run",
        scope={},
        secrecy="CONFIDENTIAL",
        integrity="MEDIUM",
        ttl_seconds=3600
    )
    
    # Verify it is valid initially
    assert cap_mgr.verify_capability(cap) is True
    
    # Revoke agent via CapabilityManager
    cap_mgr.revoke_agent("did:walmerklx:test_agent")
    
    # Check block status
    assert cap_mgr.is_agent_blocked("did:walmerklx:test_agent") is True
    
    # Verify capability is now denied
    assert cap_mgr.verify_capability(cap) is False


def test_soar_orchestrator_integration(tmp_path, db_path):
    cert_dir = os.path.join(tmp_path, "certs")
    cm = CertManager(cert_dir=cert_dir)
    id_mgr = IdentityManager("TestAgent", cm, cert_dir=cert_dir)
    registry = PeerRegistry(cm)
    cap_mgr = CapabilityManager(id_mgr, registry, db_path=db_path)
    
    prov_tracker = ProvenanceTracker(db_path=db_path)
    sb = WasmSandbox()
    
    soar = SOAROrchestrator(
        sandbox=sb,
        capability_manager=cap_mgr,
        provenance_tracker=prov_tracker
    )
    
    # Register some provenance
    prov_id = prov_tracker.register_input(
        agent_id="did:walmerklx:rogue_agent",
        source_type="USER",
        data="attack payload",
        integrity="LOW",
        secrecy="PUBLIC"
    )
    
    # Execute ISOLATE response on SOAR
    context = {
        "reason": "Test isolation",
        "risk_level": "CRITICAL",
        "provenance_result": {"prov_id": prov_id}
    }
    
    res = soar.execute_response(
        action="ISOLATE",
        agent_id="did:walmerklx:rogue_agent",
        context=context,
        request_id="req_test_isolate"
    )
    
    assert res["success"] is True
    assert res["quarantined"] is True
    assert soar.is_quarantined("did:walmerklx:rogue_agent") is True
    
    # Verify capability is revoked in CapabilityManager
    assert cap_mgr.is_agent_blocked("did:walmerklx:rogue_agent") is True
    
    # Verify provenance node is marked TAINTED
    node = prov_tracker.get_node(prov_id)
    assert node is not None
    assert node.taint_state == "TAINTED"
