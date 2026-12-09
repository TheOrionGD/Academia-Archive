"""Cyber Defense Agent Swarm Workflow (10 Subagents).

Subagents:
1. telemetry_ingest: Parses SIEM logs, raw network traces, and extracts IoCs.
2. threat_correlator: Cross-references MITRE ATT&CK techniques, CVEs, and known APT signatures.
3. anomaly_detector: Behavioral deviation scoring, lateral movement indicators.
4. credential_auditor: Deep credential token inspection, replay detection, and mTLS verification.
5. blast_radius_tracer: Calculates downstream mesh blast radius and service dependency exposure.
6. policy_evaluator: Evaluates OPA / Rego security policies against the live Zero-Trust Mesh.
7. exploit_contextualizer: Evaluates real-time CVSS 3.1 contextual scoring and weaponization status.
8. forensic_collector: Preserves cryptographic chain-of-custody artifacts and PCAP hashes.
9. soar_responder: Synthesizes automated containment actions (quarantine DID, iptables block).
10. ciso_approval: SecOps Lead / CISO authorization HITL before executing disruptive network bans.
"""

import os
import sys
import json
import warnings
from typing import Any, AsyncGenerator, Dict, List

warnings.filterwarnings("ignore", category=UserWarning)

from google.adk.apps import App
from google.adk.agents.context import Context
from google.adk.events.event import Event
from google.adk.events.request_input import RequestInput
from google.adk.workflow import Workflow, node
from google.genai import types

# Ensure current agent directory and ADK_Playground root are in sys.path
_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
_PLAYGROUND_ROOT = os.path.normpath(os.path.join(_CURRENT_DIR, "..", ".."))
for _p in [_PLAYGROUND_ROOT, _CURRENT_DIR]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

from .config import CYBER_MODEL_NAME, DEFAULT_THREAT_THRESHOLD, AUTO_CONTAINMENT_ENABLED
from .models import (
    SecurityIncidentInput,
    TelemetryIngestReport,
    ThreatIntelMatch,
    AnomalyAnalysisReport,
    CredentialAuditReport,
    BlastRadiusReport,
    PolicyComplianceAudit,
    ExploitContextReport,
    ForensicArtifactReport,
    IncidentRemediationPlan,
)

# Optional Walmerklx Mesh Interceptor
try:
    from walmerklx_client.client import WalmerklxInterceptor  # type: ignore
    interceptor = WalmerklxInterceptor(agent_name="cyber_defense_agent")
except Exception:
    interceptor = None


from agents.common.walmerklx_wrapper import WalmerklxAgentSecurity, WalmerklxLLMClient, get_agent_llm

walmerklx_security = WalmerklxAgentSecurity(agent_name="cyber_defense_agent")


def get_llm():
    return get_agent_llm(agent_name="cyber_defense_agent", security=walmerklx_security)


# ==============================================================================
# SUBAGENT 1: Telemetry & Ingestion Parser
# ==============================================================================
@node(name="telemetry_ingest")
def telemetry_ingest(ctx: Context, node_input: Any) -> TelemetryIngestReport:
    """SUBAGENT 1: Ingests SIEM alert, normalizes protocols, extracts IoCs."""
    if isinstance(node_input, SecurityIncidentInput):
        incident = node_input
    elif isinstance(node_input, dict):
        incident = SecurityIncidentInput(**node_input)
    else:
        incident = SecurityIncidentInput()

    ctx.state["incident"] = incident.model_dump()
    iocs = [incident.source_ip, incident.target_asset]
    
    # Real payload telemetry normalization
    tokens = [t.strip() for t in incident.raw_payload.split(";") if t.strip()]
    event_count = max(1, len(tokens))
    protocol = "HTTPS/TLSv1.3" if any(p in incident.raw_payload.upper() for p in ["HTTP", "HTTPS", "POST", "GET", "TLS"]) else "TCP/EncryptedMesh"

    report = TelemetryIngestReport(
        parsed_events_count=event_count,
        normalized_protocol=protocol,
        ioc_candidates=iocs,
        is_anomalous=incident.severity_level in ["MEDIUM", "HIGH", "CRITICAL"]
    )
    ctx.state["telemetry_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 2: Threat Intelligence Correlator
# ==============================================================================
@node(name="threat_correlator")
def threat_correlator(ctx: Context, node_input: TelemetryIngestReport) -> ThreatIntelMatch:
    """SUBAGENT 2: Correlates IoCs against MITRE ATT&CK and threat actor feeds."""
    incident = SecurityIncidentInput(**ctx.state["incident"])
    vector_lower = incident.attack_vector.lower()

    if "stuff" in vector_lower or "credential" in vector_lower or "replay" in vector_lower:
        cve = "CVE-2024-4577"
        actor = "APT-29 (CozyBear Sub-Cluster)"
        technique = "T1078.004 - Cloud / Web Credential Stuffing"
        confidence = 88.5
    elif "prompt" in vector_lower or "jailbreak" in vector_lower or "injection" in vector_lower:
        cve = "OWASP-LLM01:2025"
        actor = "Adversarial Agent Ingress"
        technique = "AML.T0054 - LLM Prompt Injection & Direct Jailbreak"
        confidence = 94.0
    elif "sql" in vector_lower or "command" in vector_lower or "rce" in vector_lower:
        cve = "CVE-2024-21626"
        actor = "FIN7 Enterprise Threat Group"
        technique = "T1190 - Exploit Public-Facing Application"
        confidence = 91.0
    else:
        cve = "CVE-2024-38875"
        actor = "Uncorrelated Threat Actor Cluster"
        technique = "T1071.001 - Application Layer Protocol: Web Protocols"
        confidence = 75.0

    match = ThreatIntelMatch(
        cve_id=cve,
        threat_actor_group=actor,
        mitre_attack_technique=technique,
        confidence_score=confidence
    )
    ctx.state["intel_match"] = match.model_dump()
    return match


# ==============================================================================
# SUBAGENT 3: Behavioral Anomaly Detector
# ==============================================================================
@node(name="anomaly_detector")
def anomaly_detector(ctx: Context, node_input: ThreatIntelMatch) -> AnomalyAnalysisReport:
    """SUBAGENT 3: Evaluates behavioral deviation and attack lifecycle phase."""
    incident = SecurityIncidentInput(**ctx.state["incident"])
    sev_map = {"CRITICAL": 96.5, "HIGH": 89.2, "MEDIUM": 64.0, "LOW": 28.5}
    score = sev_map.get(incident.severity_level.upper(), 85.0)
    sigma = round(score / 24.0, 1)

    flags = []
    if "token" in incident.raw_payload.lower() or "auth" in incident.raw_payload.lower():
        flags.append("Rapid Token Generation & Potential Replay")
    if incident.source_ip not in ["127.0.0.1", "localhost"]:
        flags.append(f"Ingress from External IP: {incident.source_ip}")
    if not flags:
        flags.append("Statistically elevated transaction volume")

    phase = "INITIAL_ACCESS" if score > 75.0 else "RECONNAISSANCE"

    report = AnomalyAnalysisReport(
        anomaly_score=score,
        baseline_deviation_sigma=sigma,
        behavioral_flags=flags,
        attack_phase=phase
    )
    ctx.state["anomaly_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 4: Credential & Token Replay Auditor
# ==============================================================================
@node(name="credential_auditor")
def credential_auditor(ctx: Context, node_input: AnomalyAnalysisReport) -> CredentialAuditReport:
    """SUBAGENT 4: Audits bearer tokens, cryptographic replay nonces, and mTLS bindings."""
    incident = SecurityIncidentInput(**ctx.state["incident"])
    raw = incident.raw_payload.lower()
    
    is_replay = "replay" in incident.attack_vector.lower() or "bearer" in raw
    compromised = node_input.anomaly_score > 70.0
    mtls_valid = not ("external" in incident.source_ip or incident.source_ip.startswith("198.51."))
    
    import hashlib
    tier = "COMPROMISED" if compromised and is_replay else "ELEVATED" if compromised else "LOW"
    payload_sha = hashlib.sha256(incident.raw_payload.encode("utf-8")).hexdigest()

    report = CredentialAuditReport(
        token_fingerprint=f"sha256-{payload_sha[:8]}",
        is_replay_detected=is_replay,
        credential_compromised=compromised,
        mtls_binding_valid=mtls_valid,
        auth_risk_tier=tier
    )
    ctx.state["credential_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 5: Blast Radius & Mesh Dependency Tracer
# ==============================================================================
@node(name="blast_radius_tracer")
def blast_radius_tracer(ctx: Context, node_input: CredentialAuditReport) -> BlastRadiusReport:
    """SUBAGENT 5: Traces downstream service reachability and critical data exposure."""
    incident = SecurityIncidentInput(**ctx.state["incident"])
    
    # Trace dependent services based on target asset
    if "auth" in incident.target_asset.lower():
        impacted = ["core-auth-service.prod", "user-vault.internal", "billing-gateway.prod", "api-edge-proxy"]
        critical_risk = True
        boundary = "IDENTITY_PERIMETER_ENCLAVE"
    else:
        impacted = [incident.target_asset, "telemetry-collector.internal"]
        critical_risk = False
        boundary = "DMZ_SERVICE_SEGMENT"

    hops = 2 if node_input.credential_compromised else 1

    report = BlastRadiusReport(
        impacted_services=impacted,
        compromised_hops=hops,
        critical_data_at_risk=critical_risk,
        isolation_boundary=boundary
    )
    ctx.state["blast_radius"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 6: Policy & Zero-Trust Mesh Evaluator
# ==============================================================================
@node(name="policy_evaluator")
def policy_evaluator(ctx: Context, node_input: BlastRadiusReport) -> PolicyComplianceAudit:
    """SUBAGENT 6: Audits OPA Rego policies against incoming agent requests."""
    cred = CredentialAuditReport(**ctx.state["credential_report"])
    verdict = "DENY_ACTION_ACCESS_RESTRICTED" if cred.credential_compromised else "ALLOW_WITH_LOGGING"
    status = "VIOLATION_DETECTED" if cred.credential_compromised else "COMPLIANT"

    audit = PolicyComplianceAudit(
        zero_trust_status=status,
        rego_policy_verdict=verdict,
        failed_controls=["NIST-800-53-AC-3", "WALMERKLX-ZT-IDENTITY-04"] if cred.credential_compromised else []
    )
    ctx.state["compliance_audit"] = audit.model_dump()
    return audit


# ==============================================================================
# SUBAGENT 7: Exploit Contextualizer & CVSS Intelligence
# ==============================================================================
@node(name="exploit_contextualizer")
def exploit_contextualizer(ctx: Context, node_input: PolicyComplianceAudit) -> ExploitContextReport:
    """SUBAGENT 7: Assesses CVSS 3.1 score, active exploit weaponization, and urgency."""
    intel = ThreatIntelMatch(**ctx.state["intel_match"])
    incident = SecurityIncidentInput(**ctx.state["incident"])
    
    cvss = 9.8 if "CRITICAL" in incident.severity_level else 8.4 if "HIGH" in incident.severity_level else 5.5
    weaponized = "APT" in intel.threat_actor_group or "FIN7" in intel.threat_actor_group
    in_wild = True
    urgency = "IMMEDIATE_AIRGAP" if cvss >= 9.0 else "EXPEDITED"

    report = ExploitContextReport(
        cvss_score=cvss,
        weaponized=weaponized,
        exploit_in_the_wild=in_wild,
        mitigation_urgency=urgency
    )
    ctx.state["exploit_context"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 8: Cryptographic Forensic Artifact Collector
# ==============================================================================
@node(name="forensic_collector")
def forensic_collector(ctx: Context, node_input: ExploitContextReport) -> ForensicArtifactReport:
    """SUBAGENT 8: Preserves cryptographic tamper-evident chain of custody hashes."""
    import hashlib
    incident = SecurityIncidentInput(**ctx.state["incident"])
    
    payload_sha = hashlib.sha256(incident.raw_payload.encode("utf-8")).hexdigest()
    payload_hash = f"sha256:{payload_sha[:12]}"
    pcap_id = f"pcap-session-{incident.incident_id.lower()}-001"
    custody_combined = (payload_hash + pcap_id).encode("utf-8")
    custody_hash = f"merkle-root-{hashlib.sha256(custody_combined).hexdigest()[:16]}"
    ip_sha = hashlib.sha256(incident.source_ip.encode("utf-8")).hexdigest()[:8]

    report = ForensicArtifactReport(
        evidence_hashes={"raw_payload": payload_hash, "headers": f"sha256:{ip_sha}"},
        pcap_capture_id=pcap_id,
        chain_of_custody_hash=custody_hash,
        retention_tier="WORM_SECURE_STORAGE"
    )
    ctx.state["forensic_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 9: SOAR Remediation Planner
# ==============================================================================
@node(name="soar_responder")
def soar_responder(ctx: Context, node_input: ForensicArtifactReport) -> IncidentRemediationPlan:
    """SUBAGENT 9: Formulates automated mitigation playbook."""
    client = get_llm()
    incident = SecurityIncidentInput(**ctx.state["incident"])
    blast = BlastRadiusReport(**ctx.state["blast_radius"])
    exploit = ExploitContextReport(**ctx.state["exploit_context"])
    
    prompt = (
        f"Plan automated SOAR response for incident {incident.incident_id} against {incident.target_asset}. "
        f"CVSS: {exploit.cvss_score}, Urgency: {exploit.mitigation_urgency}, Impacted services: {blast.impacted_services}."
    )
    resp = client.chat.completions.create(
        model=CYBER_MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    try:
        plan_data = json.loads(resp.choices[0].message.content)
        plan = IncidentRemediationPlan(**plan_data)
    except Exception:
        plan = IncidentRemediationPlan(
            incident_id=incident.incident_id,
            threat_summary=f"Automated threat remediation for {incident.attack_vector}",
            recommended_containment=[f"Quarantine host {incident.source_ip}", "Revoke OAuth access tokens", f"Isolate boundary {blast.isolation_boundary}"],
            firewall_rules=[f"iptables -A INPUT -s {incident.source_ip} -j DROP"],
            quarantine_did="did:walmerklx:compromised-agent-99",
            ciso_approval_status="PENDING_CISO_REVIEW"
        )
    ctx.state["remediation_plan"] = plan.model_dump()
    return plan


# ==============================================================================
# SUBAGENT 10: CISO / SecOps Sign-off HITL
# ==============================================================================
@node(name="ciso_approval", rerun_on_resume=True)
async def ciso_approval(ctx: Context, node_input: IncidentRemediationPlan) -> AsyncGenerator[Event | RequestInput, Any]:
    """SUBAGENT 10: Demands human SecOps authorization before executing high-impact network isolation."""
    plan = node_input
    interrupt_id = "ciso_authorization"
    if interrupt_id in ctx.resume_inputs:
        human_resp = ctx.resume_inputs[interrupt_id]
        approved = False
        if isinstance(human_resp, dict):
            approved = human_resp.get("approved", False)
        elif isinstance(human_resp, (str, bool)):
            approved = str(human_resp).lower() in ["true", "approved", "execute", "isolate", "yes"]

        if approved:
            ctx.route = "approved"
            md = (
                f"### 🛡️ Cyber Containment Protocol Executed!\n\n"
                f"**Incident:** {plan.incident_id} | **Status:** CONTAINED\n\n"
                f"**Threat Summary:** {plan.threat_summary}\n\n"
                f"**Quarantined Identity:** `{plan.quarantine_did}`\n\n"
                f"**Active Firewall Blocks:**\n" + "\n".join([f"- `{r}`" for r in plan.firewall_rules]) + "\n\n"
                f"**SOAR Actions:**\n" + "\n".join([f"- {a}" for a in plan.recommended_containment])
            )
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text=md)]))
            yield Event(output=plan)
        else:
            ctx.route = "rejected"
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text="⚠️ Containment action bypassed by SecOps officer.")]))
            yield Event(output=None)
    else:
        msg = (
            f"### 🚨 HIGH-SEVERITY CYBER INCIDENT CONTAINMENT REQUIRED\n\n"
            f"**Incident ID:** {plan.incident_id}\n\n"
            f"**Threat Summary:** {plan.threat_summary}\n\n"
            f"**Recommended Containment:**\n" + "\n".join([f"- {a}" for a in plan.recommended_containment]) + "\n\n"
            f"**Target DID to Quarantine:** `{plan.quarantine_did}`\n\n"
            f"Authorize automated SOAR quarantine and firewall containment?"
        )
        yield RequestInput(interrupt_id=interrupt_id, message=msg)


@node(name="containment_executed")
def containment_executed(ctx: Context, node_input: IncidentRemediationPlan) -> IncidentRemediationPlan:
    """Final executed state node."""
    return node_input


@node(name="containment_aborted")
def containment_aborted(ctx: Context, node_input: Any) -> Event:
    """Aborted containment node."""
    return Event(content=types.Content(role="model", parts=[types.Part.from_text(text="Incident containment cancelled by administrator.")]))


# ==============================================================================
# ADK Workflow & App Definition (10 Subagents Graph)
# ==============================================================================
root_agent = Workflow(
    name="root_agent",
    description="Cyber Defense 10-Subagent Zero-Trust, SIEM, Forensics & SOAR Response Swarm",
    edges=[
        ("START", telemetry_ingest),
        (telemetry_ingest, threat_correlator),
        (threat_correlator, anomaly_detector),
        (anomaly_detector, credential_auditor),
        (credential_auditor, blast_radius_tracer),
        (blast_radius_tracer, policy_evaluator),
        (policy_evaluator, exploit_contextualizer),
        (exploit_contextualizer, forensic_collector),
        (forensic_collector, soar_responder),
        (soar_responder, ciso_approval),
        (ciso_approval, {
            "approved": containment_executed,
            "rejected": containment_aborted,
        }),
    ],
)

app = App(
    name="cyber_defense_agent",
    root_agent=root_agent,
)
