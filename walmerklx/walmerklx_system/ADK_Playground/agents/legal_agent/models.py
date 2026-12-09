"""Pydantic data models for the 10-subagent Legal & Regulatory Swarm."""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ContractReviewInput(BaseModel):
    """Contract or enterprise agreement to analyze."""
    contract_title: str = Field(default="Master SaaS & Multi-Agent License Agreement", description="Contract title")
    parties: List[str] = Field(default_factory=lambda: ["Walmerklx Technologies Inc.", "Enterprise Global Corp"], description="Contractual parties")
    jurisdiction: str = Field(default="Delaware, USA / EU GDPR Cross-Border", description="Governing legal jurisdiction")
    contract_text: str = Field(
        default="The Vendor provides unlimited automated agent decision execution. Customer assumes all direct liability. Cross-border PII transfer authorized without standard contractual clauses.",
        description="Core operative contract clauses"
    )
    contract_value_usd: float = Field(default=120000.0, description="Annual contract value in USD")


class ClauseExtractionReport(BaseModel):
    """Output from clause segmentation subagent."""
    extracted_clauses_count: int
    indemnity_clause_present: bool
    limitation_of_liability_cap_usd: float
    data_transfer_mechanisms: List[str]


class RiskAnomalyAssessment(BaseModel):
    """Redline legal risk identification."""
    high_risk_clauses: List[str]
    unbalanced_terms_score: float  # 0 to 100
    indemnity_exposure_usd: float


class LiabilityCapAnalysis(BaseModel):
    """Liability cap, super-cap carveouts, and aggregate exposure evaluation."""
    proposed_cap_usd: float
    super_cap_exceptions: List[str]
    consequential_damages_waived: bool
    cap_adequacy_verdict: str  # ACCEPTABLE, UNFAVORABLE, CATASTROPHIC_UNLIMITED


class PrivacyGdprAudit(BaseModel):
    """GDPR / CCPA / EU AI Act compliance audit."""
    gdpr_article_compliance: bool
    ai_act_risk_tier: str  # MINIMAL, SPECIFIC_TRANSPARENCY, HIGH_RISK
    mandatory_amendments: List[str]


class IpOwnershipAudit(BaseModel):
    """Intellectual property assignment, derivative works, and model training rights."""
    ai_generated_output_ownership: str  # CUSTOMER_EXCLUSIVE, VENDOR_SHARED
    model_training_license_granted: bool
    ip_indemnity_coverage: str
    warranty_adequacy: bool


class SlaTerminationAudit(BaseModel):
    """Service level agreements, termination for convenience, and cure windows."""
    uptime_commitment_pct: float
    termination_notice_days: int
    termination_for_convenience: bool
    transition_assistance_included: bool


class PrecedentMatcherReport(BaseModel):
    """Comparison against internal enterprise playbook & historical deals."""
    conformance_with_playbook_pct: float
    recommended_redlines: List[str]


class JurisdictionEnforceabilityReport(BaseModel):
    """Governing law, arbitration forums, and cross-border enforceability."""
    governing_law: str
    dispute_resolution_forum: str
    cross_border_enforceability_grade: str  # PRIME, ENFORCEABLE_WITH_CONDITIONS, UNENFORCEABLE
    mandatory_statutory_overrides: List[str]


class ExecutiveLegalAdvisory(BaseModel):
    """Final legal counsel opinion requiring General Counsel signature."""
    contract_title: str
    verdict: str  # APPROVE_EXECUTION, SIGN_WITH_CONDITIONS, REJECT_UNFAVORABLE
    executive_summary: str
    negotiation_talking_points: List[str]
    counsel_signature_status: str
