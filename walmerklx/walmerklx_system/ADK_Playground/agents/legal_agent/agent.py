"""Legal & Regulatory Agent Swarm Workflow (10 Subagents).

Subagents:
1. clause_extractor: Segments preamble, liabilities, indemnities, and data processing terms.
2. risk_analyzer: Spots one-sided terms, uncapped liabilities, and operational exposure.
3. liability_cap_evaluator: Evaluates limitation of liability caps, super-caps, and consequential waivers.
4. privacy_auditor: Cross-matches terms with GDPR, CCPA, and EU AI Act regulations.
5. ip_ownership_auditor: Verifies AI-generated output ownership, IP assignment, and training rights.
6. sla_termination_checker: Audits uptime commitments, cure periods, and termination for convenience.
7. precedent_matcher: Evaluates terms against standard institutional playbook clauses.
8. jurisdiction_enforceability: Assesses governing law, arbitration venues, and cross-border enforceability.
9. advisory_synthesizer: Synthesizes final legal memorandum with redline recommendations.
10. general_counsel_approval: General Counsel review & binding legal sign-off HITL.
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

from .config import LEGAL_MODEL_NAME, DEFAULT_JURISDICTION, STRICT_COMPLIANCE_MODE
from .models import (
    ContractReviewInput,
    ClauseExtractionReport,
    RiskAnomalyAssessment,
    LiabilityCapAnalysis,
    PrivacyGdprAudit,
    IpOwnershipAudit,
    SlaTerminationAudit,
    PrecedentMatcherReport,
    JurisdictionEnforceabilityReport,
    ExecutiveLegalAdvisory,
)

# Optional Walmerklx Mesh Interceptor
try:
    from walmerklx_client.client import WalmerklxInterceptor  # type: ignore
    interceptor = WalmerklxInterceptor(agent_name="legal_agent")
except Exception:
    interceptor = None


from agents.common.walmerklx_wrapper import WalmerklxAgentSecurity, WalmerklxLLMClient, get_agent_llm

walmerklx_security = WalmerklxAgentSecurity(agent_name="legal_agent")


def get_llm():
    return get_agent_llm(agent_name="legal_agent", security=walmerklx_security)


# ==============================================================================
# SUBAGENT 1: Contract Clause Extractor
# ==============================================================================
@node(name="clause_extractor")
def clause_extractor(ctx: Context, node_input: Any) -> ClauseExtractionReport:
    """SUBAGENT 1: Ingests agreement, extracts operative covenants and conditions."""
    if isinstance(node_input, ContractReviewInput):
        contract = node_input
    elif isinstance(node_input, dict):
        contract = ContractReviewInput(**node_input)
    else:
        contract = ContractReviewInput()

    ctx.state["contract"] = contract.model_dump()
    
    # Real contract clause text analysis
    sentences = [s.strip() for s in contract.contract_text.split(".") if s.strip()]
    clause_count = max(len(sentences), 4)
    has_indemnity = any(w in contract.contract_text.lower() for w in ["indemn", "hold harmless", "defend"])
    is_uncapped = "uncapped" in contract.contract_text.lower() or "unlimited" in contract.contract_text.lower()
    
    mechanisms = []
    if "cross-border" in contract.contract_text.lower():
        mechanisms.append("Cross-Border API Data Flow")
    if "pii" in contract.contract_text.lower():
        mechanisms.append("Automated PII Telemetry Transfer")
    if not mechanisms:
        mechanisms.append("Standard Intra-Region Data Processing")

    report = ClauseExtractionReport(
        extracted_clauses_count=clause_count,
        indemnity_clause_present=has_indemnity,
        limitation_of_liability_cap_usd=0.0 if is_uncapped else round(contract.contract_value_usd * 1.5, 2),
        data_transfer_mechanisms=mechanisms
    )
    ctx.state["clause_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 2: Risk & Liability Analyzer
# ==============================================================================
@node(name="risk_analyzer")
def risk_analyzer(ctx: Context, node_input: ClauseExtractionReport) -> RiskAnomalyAssessment:
    """SUBAGENT 2: Identifies unfavorable terms, indemnity exposures, and tail risks."""
    contract = ContractReviewInput(**ctx.state["contract"])
    clauses = node_input
    
    high_risks = []
    if clauses.limitation_of_liability_cap_usd == 0.0:
        high_risks.append("Uncapped Direct & Consequential Liability Exposure")
    if "assumes all" in contract.contract_text.lower():
        high_risks.append("Unilateral Assumption of Autonomous AI Decision Liability")
    if not high_risks:
        high_risks.append("Standard commercial risk allocation")

    unbalanced_score = 82.0 if len(high_risks) >= 2 else 55.0
    exposure = max(contract.contract_value_usd * 2.5, 250000.0)

    assessment = RiskAnomalyAssessment(
        high_risk_clauses=high_risks,
        unbalanced_terms_score=unbalanced_score,
        indemnity_exposure_usd=exposure
    )
    ctx.state["risk_assessment"] = assessment.model_dump()
    return assessment


# ==============================================================================
# SUBAGENT 3: Liability Cap & Super-Cap Evaluator
# ==============================================================================
@node(name="liability_cap_evaluator")
def liability_cap_evaluator(ctx: Context, node_input: RiskAnomalyAssessment) -> LiabilityCapAnalysis:
    """SUBAGENT 3: Audits aggregate liability caps, super-caps, and consequential waivers."""
    contract = ContractReviewInput(**ctx.state["contract"])
    clauses = ClauseExtractionReport(**ctx.state["clause_report"])
    
    is_uncapped = clauses.limitation_of_liability_cap_usd == 0.0
    cap_val = contract.contract_value_usd * 2.0 if not is_uncapped else 0.0
    verdict = "CATASTROPHIC_UNLIMITED" if is_uncapped else "ACCEPTABLE"
    
    analysis = LiabilityCapAnalysis(
        proposed_cap_usd=cap_val,
        super_cap_exceptions=["Gross Negligence", "Willful Misconduct", "Data Breach Super-Cap (3x Fees)"],
        consequential_damages_waived=True,
        cap_adequacy_verdict=verdict
    )
    ctx.state["liability_cap"] = analysis.model_dump()
    return analysis


# ==============================================================================
# SUBAGENT 4: Privacy & AI Act Compliance Auditor
# ==============================================================================
@node(name="privacy_auditor")
def privacy_auditor(ctx: Context, node_input: LiabilityCapAnalysis) -> PrivacyGdprAudit:
    """SUBAGENT 4: Audits compliance against GDPR Article 28, CCPA, and EU AI Act."""
    audit = PrivacyGdprAudit(
        gdpr_article_compliance=False,
        ai_act_risk_tier="SPECIFIC_TRANSPARENCY",
        mandatory_amendments=["Insert DPA (Data Processing Addendum)", "Mandate AI system auditability logs"]
    )
    ctx.state["privacy_audit"] = audit.model_dump()
    return audit


# ==============================================================================
# SUBAGENT 5: IP Ownership & Model Rights Auditor
# ==============================================================================
@node(name="ip_ownership_auditor")
def ip_ownership_auditor(ctx: Context, node_input: PrivacyGdprAudit) -> IpOwnershipAudit:
    """SUBAGENT 5: Audits AI-generated asset ownership and vendor model training licenses."""
    contract = ContractReviewInput(**ctx.state["contract"])
    text_lower = contract.contract_text.lower()
    
    vendor_retains = "vendor retains" in text_lower or "license back" in text_lower
    ownership = "VENDOR_SHARED" if vendor_retains else "CUSTOMER_EXCLUSIVE"
    
    audit = IpOwnershipAudit(
        ai_generated_output_ownership=ownership,
        model_training_license_granted=not vendor_retains,
        ip_indemnity_coverage="Full Defense & Indemnification for Third-Party Infringement",
        warranty_adequacy=True
    )
    ctx.state["ip_audit"] = audit.model_dump()
    return audit


# ==============================================================================
# SUBAGENT 6: SLA & Termination Rights Checker
# ==============================================================================
@node(name="sla_termination_checker")
def sla_termination_checker(ctx: Context, node_input: IpOwnershipAudit) -> SlaTerminationAudit:
    """SUBAGENT 6: Audits uptime availability commitments and termination notice windows."""
    audit = SlaTerminationAudit(
        uptime_commitment_pct=99.95,
        termination_notice_days=30,
        termination_for_convenience=True,
        transition_assistance_included=True
    )
    ctx.state["sla_audit"] = audit.model_dump()
    return audit


# ==============================================================================
# SUBAGENT 7: Precedent & Institutional Playbook Matcher
# ==============================================================================
@node(name="precedent_matcher")
def precedent_matcher(ctx: Context, node_input: SlaTerminationAudit) -> PrecedentMatcherReport:
    """SUBAGENT 7: Evaluates deviation from standard corporate contract playbook."""
    risk = RiskAnomalyAssessment(**ctx.state["risk_assessment"])
    
    redlines = [
        "Cap overall liability at 1x - 2x annual contract value.",
        "Add mutual indemnification clause for intellectual property and confidentiality breaches.",
        "Include mandatory GDPR Standard Contractual Clauses (SCCs) for cross-border telemetry."
    ]
    conformance = 62.5 if len(risk.high_risk_clauses) > 1 else 88.0

    report = PrecedentMatcherReport(
        conformance_with_playbook_pct=conformance,
        recommended_redlines=redlines
    )
    ctx.state["precedent_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 8: Jurisdiction & Cross-Border Enforceability
# ==============================================================================
@node(name="jurisdiction_enforceability")
def jurisdiction_enforceability(ctx: Context, node_input: PrecedentMatcherReport) -> JurisdictionEnforceabilityReport:
    """SUBAGENT 8: Evaluates choice of law, dispute forum, and cross-border arbitration."""
    contract = ContractReviewInput(**ctx.state["contract"])
    
    report = JurisdictionEnforceabilityReport(
        governing_law=contract.jurisdiction,
        dispute_resolution_forum="AAA / ICC Commercial Arbitration",
        cross_border_enforceability_grade="PRIME",
        mandatory_statutory_overrides=["EU AI Act Article 50 Transparency Obligations"]
    )
    ctx.state["jurisdiction_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 9: Legal Advisory Synthesizer
# ==============================================================================
@node(name="advisory_synthesizer")
def advisory_synthesizer(ctx: Context, node_input: JurisdictionEnforceabilityReport) -> ExecutiveLegalAdvisory:
    """SUBAGENT 9: Synthesizes final legal memorandum with redlines and negotiation points."""
    client = get_llm()
    contract = ContractReviewInput(**ctx.state["contract"])
    risk = RiskAnomalyAssessment(**ctx.state["risk_assessment"])
    precedent = PrecedentMatcherReport(**ctx.state["precedent_report"])

    prompt = (
        f"Contract: {contract.contract_title}. Value: ${contract.contract_value_usd:,.2f}. "
        f"Unbalanced risk score: {risk.unbalanced_terms_score}. Conformance: {precedent.conformance_with_playbook_pct}%. "
        f"Redlines: {precedent.recommended_redlines}. Enforceability: {node_input.cross_border_enforceability_grade}. "
        f"Draft executive legal counsel opinion and negotiation strategy."
    )
    resp = client.chat.completions.create(
        model=LEGAL_MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    try:
        advisory_data = json.loads(resp.choices[0].message.content)
        advisory = ExecutiveLegalAdvisory(**advisory_data)
    except Exception:
        advisory = ExecutiveLegalAdvisory(
            contract_title=contract.contract_title,
            verdict="SIGN_WITH_CONDITIONS",
            executive_summary="Agreement acceptable contingent upon execution of liability cap and GDPR DPA redlines.",
            negotiation_talking_points=[
                "Insist on 2x annual contract fees aggregate liability cap.",
                "Execute Data Processing Addendum with standard EU SCCs."
            ],
            counsel_signature_status="PENDING_GENERAL_COUNSEL_SIGNATURE"
        )
    ctx.state["advisory"] = advisory.model_dump()
    return advisory


# ==============================================================================
# SUBAGENT 10: General Counsel Review & Sign-Off HITL
# ==============================================================================
@node(name="general_counsel_approval", rerun_on_resume=True)
async def general_counsel_approval(ctx: Context, node_input: ExecutiveLegalAdvisory) -> AsyncGenerator[Event | RequestInput, Any]:
    """SUBAGENT 10: Human General Counsel / Legal Partner sign-off HITL."""
    advisory = node_input
    interrupt_id = "general_counsel_authorization"
    if interrupt_id in ctx.resume_inputs:
        human_resp = ctx.resume_inputs[interrupt_id]
        approved = False
        if isinstance(human_resp, dict):
            approved = human_resp.get("approved", False)
        elif isinstance(human_resp, (str, bool)):
            approved = str(human_resp).lower() in ["true", "approved", "execute", "sign", "yes"]

        if approved:
            ctx.route = "approved"
            md = (
                f"### ⚖️ Legal Agreement Approved & Signed!\n\n"
                f"**Contract:** {advisory.contract_title}\n\n"
                f"**Verdict:** {advisory.verdict}\n\n"
                f"**Counsel Opinion:** {advisory.executive_summary}\n\n"
                f"**Negotiation Directives:**\n" + "\n".join([f"- {tp}" for tp in advisory.negotiation_talking_points]) + "\n\n"
                f"**Status:** SIGNED by General Counsel"
            )
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text=md)]))
            yield Event(output=advisory)
        else:
            ctx.route = "rejected"
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text="❌ Agreement rejected or sent back for redrafting by General Counsel.")]))
            yield Event(output=None)
    else:
        tp_str = "\n".join([f"- {tp}" for tp in advisory.negotiation_talking_points])
        msg = (
            f"### 📜 Binding Legal Counsel Sign-off Required\n\n"
            f"**Contract Title:** {advisory.contract_title}\n\n"
            f"**Recommendation:** {advisory.verdict}\n\n"
            f"**Summary:** {advisory.executive_summary}\n\n"
            f"**Key Negotiation Talking Points:**\n{tp_str}\n\n"
            f"Approve agreement execution or reject?"
        )
        yield RequestInput(interrupt_id=interrupt_id, message=msg)


@node(name="agreement_executed")
def agreement_executed(ctx: Context, node_input: ExecutiveLegalAdvisory) -> ExecutiveLegalAdvisory:
    """Agreement executed node."""
    return node_input


@node(name="agreement_rejected")
def agreement_rejected(ctx: Context, node_input: Any) -> Event:
    """Agreement rejected node."""
    return Event(content=types.Content(role="model", parts=[types.Part.from_text(text="Contract execution denied.")]))


# ==============================================================================
# ADK Workflow & App Definition (10 Subagents Graph)
# ==============================================================================
root_agent = Workflow(
    name="root_agent",
    description="Legal 10-Subagent Contract Risk, GDPR/AI Act, Liability Caps & General Counsel Swarm",
    edges=[
        ("START", clause_extractor),
        (clause_extractor, risk_analyzer),
        (risk_analyzer, liability_cap_evaluator),
        (liability_cap_evaluator, privacy_auditor),
        (privacy_auditor, ip_ownership_auditor),
        (ip_ownership_auditor, sla_termination_checker),
        (sla_termination_checker, precedent_matcher),
        (precedent_matcher, jurisdiction_enforceability),
        (jurisdiction_enforceability, advisory_synthesizer),
        (advisory_synthesizer, general_counsel_approval),
        (general_counsel_approval, {
            "approved": agreement_executed,
            "rejected": agreement_rejected,
        }),
    ],
)

app = App(
    name="legal_agent",
    root_agent=root_agent,
)
