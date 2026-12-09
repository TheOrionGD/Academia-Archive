"""Pydantic data models for the 10-subagent DevSecOps Pipeline Swarm."""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class PipelineDeploymentInput(BaseModel):
    """Release candidate container build and commit metadata."""
    service_name: str = Field(default="payment-mesh-gateway", description="Microservice or repo name")
    commit_sha: str = Field(default="e4b81c2f90ab", description="Git commit hash")
    branch: str = Field(default="release/v2.4.0", description="Git branch")
    container_image: str = Field(default="registry.walmerklx.internal/mesh/gateway:v2.4.0", description="OCI container tag")
    target_environment: str = Field(default="production", description="staging, preprod, or production")


class SastCodeAudit(BaseModel):
    """Output from static application security analysis."""
    scanned_files_count: int
    secret_leaks_found: int
    sast_violations: List[str]
    is_code_clean: bool


class SbomDependencyAudit(BaseModel):
    """Output from Software Bill of Materials & vulnerability scanner."""
    total_packages: int
    critical_cves: List[str]
    high_cves: List[str]
    license_compliance_passed: bool


class SecretLeakAudit(BaseModel):
    """Output from entropy and pattern-based secret scanner."""
    secrets_detected: int
    entropy_scanned_files: int
    findings: List[str]
    clean_posture: bool


class LicenseComplianceReport(BaseModel):
    """Open-source software license compatibility audit."""
    audited_licenses: List[str]
    copyleft_violations: List[str]
    commercial_use_approved: bool
    compliance_grade: str


class IacSecurityReport(BaseModel):
    """Infrastructure-as-Code Terraform/K8s posture audit."""
    misconfigurations: List[str]
    privileged_containers_detected: bool
    network_policy_enforced: bool


class ContainerLayerAudit(BaseModel):
    """OCI container image layer and root execution inspection."""
    base_image_digest: str
    layer_count: int
    runs_as_non_root: bool
    vulnerable_packages: List[str]
    layer_security_status: str


class ProvenanceVerification(BaseModel):
    """SLSA provenance and Cosign cryptographic attestation."""
    cosign_signature_valid: bool
    slsa_level: str  # SLSA Build L1, L2, L3
    build_builder_did: str


class DastFuzzReport(BaseModel):
    """Dynamic application security testing and API fuzzing audit."""
    endpoints_fuzzed: int
    auth_bypass_attempts: int
    crashes_or_panics: int
    fuzzing_verdict: str


class DeploymentReleaseGate(BaseModel):
    """Final release decision requiring Lead SRE / DevSecOps Manager approval."""
    service_name: str
    target_environment: str
    overall_posture: str  # READY_TO_DEPLOY, BLOCKED_SECURITY_RISK
    blockers: List[str]
    rollback_plan: str
    signoff_status: str
