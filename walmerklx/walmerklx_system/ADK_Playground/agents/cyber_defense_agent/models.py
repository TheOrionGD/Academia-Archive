"""Pydantic data models for the 10-subagent Cyber Defense Swarm."""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class SecurityIncidentInput(BaseModel):
    """Incoming alert or event to inspect."""
    incident_id: str = Field(default="INC-88190", description="Incident ticket / SIEM alert ID")
    source_ip: str = Field(default="198.51.100.42", description="Originating IP / Host")
    target_asset: str = Field(default="core-auth-service.prod", description="Targeted internal asset")
    attack_vector: str = Field(default="Credential Stuffing & Token Replay", description="Suspected threat vector")
    raw_payload: str = Field(
        default="POST /oauth/token HTTP/1.1; Authorization: Bearer eyJhbGci...; X-Forwarded-For: 198.51.100.42",
        description="Raw suspicious telemetry payload"
    )
    severity_level: str = Field(default="HIGH", description="LOW, MEDIUM, HIGH, CRITICAL")


class TelemetryIngestReport(BaseModel):
    """Output from log parser and event normalizer."""
    parsed_events_count: int
    normalized_protocol: str
    ioc_candidates: List[str]
    is_anomalous: bool


class ThreatIntelMatch(BaseModel):
    """Output from threat intelligence correlator."""
    cve_id: Optional[str]
    threat_actor_group: str
    mitre_attack_technique: str
    confidence_score: float  # 0.0 - 100.0


class AnomalyAnalysisReport(BaseModel):
    """Statistical and behavioral anomaly verdict."""
    anomaly_score: float
    baseline_deviation_sigma: float
    behavioral_flags: List[str]
    attack_phase: str  # RECONNAISSANCE, INITIAL_ACCESS, LATERAL_MOVEMENT, EXFILTRATION


class CredentialAuditReport(BaseModel):
    """Deep credential, token replay, and mTLS audit."""
    token_fingerprint: str
    is_replay_detected: bool
    credential_compromised: bool
    mtls_binding_valid: bool
    auth_risk_tier: str  # LOW, ELEVATED, COMPROMISED


class BlastRadiusReport(BaseModel):
    """Downstream mesh services and assets at risk."""
    impacted_services: List[str]
    compromised_hops: int
    critical_data_at_risk: bool
    isolation_boundary: str


class PolicyComplianceAudit(BaseModel):
    """Zero-Trust Mesh & NIST/CIS policy validation."""
    zero_trust_status: str  # COMPLIANT, VIOLATION_DETECTED, REVOKED
    rego_policy_verdict: str
    failed_controls: List[str]


class ExploitContextReport(BaseModel):
    """Contextual CVSS scoring and weaponization intelligence."""
    cvss_score: float
    weaponized: bool
    exploit_in_the_wild: bool
    mitigation_urgency: str  # ROUTINE, EXPEDITED, IMMEDIATE_AIRGAP


class ForensicArtifactReport(BaseModel):
    """Cryptographic chain-of-custody evidence preservation."""
    evidence_hashes: Dict[str, str]
    pcap_capture_id: str
    chain_of_custody_hash: str
    retention_tier: str  # WORM_SECURE_STORAGE


class IncidentRemediationPlan(BaseModel):
    """Final SOAR containment & response advisory requiring SecOps approval."""
    incident_id: str
    threat_summary: str
    recommended_containment: List[str]
    firewall_rules: List[str]
    quarantine_did: Optional[str]
    ciso_approval_status: str
