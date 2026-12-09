import sys
sys.path.insert(0, '.')

from mesh.cert_manager import CertManager
from mesh.identity import IdentityManager, PeerRegistry
from mesh.capability import CapabilityManager
from siem.trust import BayesianTrustEngine
from security.risk import RiskModel
from security.decision_engine import DecisionEngine
from audit.dag_logger import DAGLogger
from audit.verifier import DAGVerifier
from soar.response import SOAROrchestrator
from wasm_sandbox.runner import WasmSandbox
import os

print("ALL IMPORTS OK")

cm = CertManager()
identity = IdentityManager('TestAgent', cm)
registry = PeerRegistry(cm)
cap_mgr = CapabilityManager(identity, registry)
cap = cap_mgr.issue_capability(identity.did, 'llm_model', 'chat_completion',
    {'mode': ['test']}, 'CONFIDENTIAL', 'MEDIUM', 3600)
assert cap_mgr.verify_capability(cap), "Capability FAILED"
print("Capability OK")

trust = BayesianTrustEngine()
trust.record_evidence('agent_a', True, 1)
mean = trust.get_expected_trust('agent_a')
print(f"Trust OK: mean={mean:.3f}")

risk = RiskModel()
r = risk.evaluate_risk(True, True, True, 0.1, 3.0, 0.8)
print(f"Risk OK: {r}")

de = DecisionEngine('test_dec.db')
d = de.evaluate('req_test', 'agent_a', 'llm_model', 'chat_completion', r,
    identity_result={'valid': True}, capability_result={'valid': True},
    opa_result={'allow': True})
assert d['decision'] == 'ALLOW', str(d)
print(f"Decision OK: {d['decision']}")

dag = DAGLogger('test_dag.db')
node = dag.log_event('req_test', 1234.0, 'TEST', 'agent_a', 'src', 'dst', [], {'ok': True})
v = DAGVerifier('test_dag.db')
assert v.verify_node(node), "DAG verify FAILED"
trace = v.trace_request('req_test')
assert len(trace) > 0, "Trace FAILED"
print(f"DAG+Verifier+Trace OK: {len(trace)} events")

sb = WasmSandbox()
possible_wasm_paths = [
    os.path.join(os.path.dirname(__file__), "..", "wasm_modules", "benign_math.wasm"),
    os.path.join(os.path.dirname(__file__), "..", "..", "wasm_modules", "benign_math.wasm"),
    os.path.join("wasm_modules", "benign_math.wasm"),
]
wasm_path = next((p for p in possible_wasm_paths if os.path.exists(p)), possible_wasm_paths[0])
res = sb.execute_tool(wasm_path, 'add', [3, 5])
print(f"WASM OK: add(3,5)={res}")
res2 = sb.execute_tool(wasm_path, 'fibonacci', [10])
print(f"WASM OK: fibonacci(10)={res2}")

soar = SOAROrchestrator(sb, cap_mgr)
sr = soar.execute_response('MONITOR', 'agent_a', {'reason': 'test'})
assert sr['success'], str(sr)
print("SOAR OK")

print()
print("=== ALL REAL COMPONENTS VERIFIED ===")
