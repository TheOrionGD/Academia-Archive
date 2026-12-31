import os
import sys
import time
import uuid
import logging
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
import httpx

_REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from walmerklx_platform.common.walmerklx_env import get_cors_origins

# Import Mesh Security Modules
from mesh.identity import IdentityManager, PeerRegistry
from mesh.capability import CapabilityManager, SignedCapability, Capability
from mesh.cert_manager import CertManager
from opaf.policy import OPAClient
from siem.telemetry import TelemetryScanner
from siem.trust import BayesianTrustEngine
from security.provenance import ProvenanceTracker
from security.risk import RiskModel
from security.decision_engine import DecisionEngine
from wasm_sandbox.runner import WasmSandbox
from soar.response import SOAROrchestrator
from audit.dag_logger import DAGLogger
from gateway.token_limiter import TokenBucketLimiter, TokenLimitExceeded, RunawayCostError
from gateway.circuit_breaker import AgentCircuitBreaker, CircuitBreakerOpenException
from security.dlp import DLPScanner
from security.guardrails import PromptGuardrail
from mesh.shadow_discovery import ShadowAgentDiscovery

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Walmerklx Interceptor Proxy")

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "Accept",
        "X-Request-ID",
        "X-Trace-Id",
        "traceparent",
        "tracestate",
        "X-Agent-ID",
        "X-Agent-Cert-PEM",
    ],
    expose_headers=["X-Request-ID", "X-Trace-Id", "traceparent"],
)

# Global Instances
cert_manager = CertManager()
identity = IdentityManager(name="Walmerklx_Interceptor", cert_manager=cert_manager)
registry = PeerRegistry(cert_manager=cert_manager)

capability_manager = CapabilityManager(identity, registry)
lattice_evaluator = OPAClient()
telemetry = TelemetryScanner()
trust_engine = BayesianTrustEngine()
provenance = ProvenanceTracker()
risk_model = RiskModel()
decision_engine = DecisionEngine()
sandbox = WasmSandbox()
soar = SOAROrchestrator(sandbox, capability_manager=capability_manager, provenance_tracker=provenance)
audit_logger = DAGLogger("walmerklx_audit.db")

# Enterprise Gateway & Protection Instances
token_limiter = TokenBucketLimiter()
circuit_breaker = AgentCircuitBreaker()
dlp_scanner = DLPScanner()
prompt_guard = PromptGuardrail()
shadow_discovery = ShadowAgentDiscovery()

ADK_TARGET_URL = os.getenv("WALMERKLX_PLAYGROUND_URL", "http://127.0.0.1:8000").rstrip("/")

def _resolve_trace_context(request: Request) -> tuple[str, str]:
    """Extract or generate W3C traceparent and 32-hex trace_id."""
    incoming_tp = request.headers.get("traceparent", "").strip()
    parts = incoming_tp.split("-")
    if len(parts) == 4 and len(parts[1]) == 32 and len(parts[2]) == 16 and parts[1] != "0" * 32:
        trace_id = parts[1].lower()
        return trace_id, incoming_tp
    incoming_tid = request.headers.get("x-trace-id", "").strip().lower()
    if len(incoming_tid) == 32 and all(c in "0123456789abcdef" for c in incoming_tid) and incoming_tid != "0" * 32:
        trace_id = incoming_tid
    else:
        trace_id = uuid.uuid4().hex
    span_id = uuid.uuid4().hex[:16]
    return trace_id, f"00-{trace_id}-{span_id}-01"


async def forward_request(request: Request, body_bytes: bytes, trace_id: str, traceparent: str) -> httpx.Response:
    query = f"?{request.url.query}" if request.url.query else ""
    url = f"{ADK_TARGET_URL}{request.url.path}{query}"
    
    headers = dict(request.headers)
    headers.pop("host", None)
    headers["traceparent"] = traceparent
    headers["X-Trace-Id"] = trace_id
    
    async with httpx.AsyncClient() as client:
        return await client.request(
            method=request.method,
            url=url,
            headers=headers,
            content=body_bytes,
            timeout=30.0
        )

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def intercept_all(request: Request, path: str):
    request_id = request.headers.get("X-Request-ID") or f"req_{uuid.uuid4().hex}"
    trace_id, traceparent = _resolve_trace_context(request)
    start_time = time.time()
    
    body_bytes = await request.body()
    agent_id = request.headers.get("X-Agent-ID", "unknown_agent")
    cert_pem = request.headers.get("X-Agent-Cert-PEM", None)
    
    # 0. SOAR Quarantine Check
    if soar.is_quarantined(agent_id):
        raise HTTPException(status_code=403, detail="Agent is quarantined by SOAR.")

    # 1. Shadow Agent / Zero Ambient Authority Check
    cert_trusted = bool(cert_pem and registry.is_trusted(cert_pem))
    shadow_eval = shadow_discovery.inspect_caller(
        agent_id=agent_id,
        cert_valid=cert_trusted,
        resource=request.url.path,
        payload_sample=body_bytes.decode('utf-8', errors='ignore')
    )

    payload_str = body_bytes.decode('utf-8', errors='ignore')

    # 2. Circuit Breaker Check
    circuit_open = False
    try:
        circuit_breaker.check_call(source_agent=agent_id, destination_agent=request.url.path)
    except CircuitBreakerOpenException as cbe:
        circuit_open = True
        logger.warning(f"[Proxy] Circuit Breaker tripped: {cbe}")

    # 3. Token-Bucket Budget Limiter
    token_exceeded = False
    try:
        token_limiter.consume(agent_id, auto_estimate_payload=payload_str)
    except (TokenLimitExceeded, RunawayCostError) as tle:
        token_exceeded = True
        logger.warning(f"[Proxy] Token budget exceeded: {tle}")

    # 4. Enterprise DLP Egress Scan
    dlp_eval = dlp_scanner.evaluate_egress(payload_str, agent_secrecy="CONFIDENTIAL")
    if dlp_eval.get("action") == "REDACT":
        payload_str = dlp_eval.get("sanitized_payload", payload_str)
        body_bytes = payload_str.encode('utf-8')

    # 5. Zero-Day Prompt Guardrail Scan
    prompt_guard_eval = prompt_guard.evaluate_payload(payload_str)
    
    # 6. Provenance & Taint
    prov_id = provenance.register_input(agent_id, "HTTP", payload_str, "MEDIUM", "CONFIDENTIAL")
    tags = provenance.get_effective_lattice_tags(agent_id)
    
    # 7. Behavioral SIEM (Drift & Entropy)
    entropy = telemetry.calculate_entropy(payload_str)
    drift = telemetry.calculate_semantic_drift(agent_id, payload_str)
    
    # 8. Bayesian Trust
    trust = trust_engine.get_expected_trust(agent_id)
    
    # 9. Risk & Decision Engine
    risk_evaluation = risk_model.evaluate_risk(
        identity_valid=cert_trusted or shadow_discovery.is_known(agent_id),
        capability_valid=True,
        opa_allow=True,
        drift_score=drift,
        entropy_score=entropy,
        trust_score=trust,
        dlp_result=dlp_eval,
        prompt_guard_result=prompt_guard_eval,
        circuit_open=circuit_open,
        token_exceeded=token_exceeded,
        is_shadow_agent=shadow_eval.get("is_shadow_agent", False)
    )
    
    decision = decision_engine.evaluate(
        request_id, agent_id, request.url.path, request.method, risk_evaluation
    )
    
    # Update Trust & Circuit Breaker
    is_positive = (decision["decision"] == "ALLOW")
    trust_engine.record_evidence(agent_id, is_positive=is_positive, weight=2 if not is_positive else 1)
    if is_positive:
        circuit_breaker.record_success(request.url.path)
    else:
        circuit_breaker.record_failure(request.url.path, reason=decision["reason"])
    
    # Execute SOAR
    soar_result = soar.execute_response(decision["soar_action"], agent_id, decision)
    
    # 10. Audit DAG Logging
    audit_data = {
        "trace_id": trace_id,
        "traceparent": traceparent,
        "path": request.url.path,
        "method": request.method,
        "risk": risk_evaluation,
        "decision": decision["decision"],
        "soar_action": decision["soar_action"],
        "entropy": entropy,
        "drift": drift,
        "trust": trust,
        "dlp": dlp_eval,
        "prompt_guard": prompt_guard_eval,
        "shadow_agent": shadow_eval.get("is_shadow_agent", False)
    }
    
    node_id = audit_logger.log_event(
        request_id=request_id,
        timestamp=time.time(),
        event_type="INTERCEPT_DECISION",
        agent_id=agent_id,
        source="proxy",
        destination=request.url.path,
        parent_nodes=[],
        event_data=audit_data
    )
    
    # Stream to WebSockets
    event_payload = {
        "node_id": node_id,
        "request_id": request_id,
        "trace_id": trace_id,
        "traceparent": traceparent,
        "agent_id": agent_id,
        "decision": decision["decision"],
        "soar_action": decision["soar_action"],
        "entropy": entropy,
        "drift": drift,
        "trust": trust,
        "risk_level": risk_evaluation.get("risk_level"),
        "reason": decision["reason"]
    }
    
    import asyncio
    for connection in active_connections:
        asyncio.create_task(connection.send_json(event_payload))
        
    if decision["decision"] == "DENY":
        return Response(
            content=f"Access Denied by Walmerklx Zero-Trust Mesh. Reason: {decision['reason']}",
            status_code=403,
            headers={"X-Request-ID": request_id, "X-Trace-Id": trace_id, "traceparent": traceparent},
        )
        
    # Forward the allowed request
    upstream_response = await forward_request(request, body_bytes, trace_id, traceparent)
    resp_headers = dict(upstream_response.headers)
    resp_headers["X-Request-ID"] = request_id
    resp_headers["X-Trace-Id"] = trace_id
    resp_headers["traceparent"] = traceparent
    
    return Response(
        content=upstream_response.content,
        status_code=upstream_response.status_code,
        headers=resp_headers
    )

from fastapi import WebSocket, WebSocketDisconnect

active_connections = []

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_connections.remove(websocket)

if __name__ == "__main__":
    import uvicorn
    # Proper port allocation: Interceptor runs on 8002
    uvicorn.run(app, host="0.0.0.0", port=8002)
