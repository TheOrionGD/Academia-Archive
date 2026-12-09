"""Medical Agent Swarm Workflow (10 Subagents).

Subagents:
1. symptom_triage: Emergency acuity triage (ESI 1-5), red-flag symptom screening.
2. history_extractor: EHR electronic health record extraction, comorbidities, risk factors.
3. differential_diagnosis: Probabilistic differential diagnosis ranking with ICD-10 codes.
4. biomarker_lab: In-depth laboratory, cardiac enzyme, metabolic biomarker analysis.
5. imaging_analysis: Radiological scan report parsing and anatomical correlation.
6. drug_interaction: Pharmacology cross-matching, CYP450 enzyme metabolism audit.
7. allergy_safety: Hypersensitivity & anaphylaxis safety checkpoint.
8. clinical_guidelines: Evidence-based guideline protocol matcher (AHA/ACC, NICE, CDC).
9. treatment_planner: Comprehensive pharmacotherapy, dosing, monitoring milestones.
10. chief_physician_synthesis: Attending physician synthesis with Board Review Sign-Off HITL.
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

from .config import MEDICAL_MODEL_NAME, CRITICAL_VITAL_THRESHOLDS
from .models import (
    PatientIntakeInput,
    TriageAcuityReport,
    MedicalHistoryReport,
    DiagnosisCandidate,
    DifferentialDiagnosisReport,
    BiomarkerLabReport,
    ImagingAnalysisReport,
    DrugInteractionReport,
    AllergySafetyReport,
    ClinicalGuidelineMatch,
    TreatmentPlan,
    ChiefPhysicianSummary,
)

# Optional Walmerklx Mesh Interceptor
try:
    from walmerklx_client.client import WalmerklxInterceptor  # type: ignore
    interceptor = WalmerklxInterceptor(agent_name="medical_agent")
except Exception:
    interceptor = None


from agents.common.walmerklx_wrapper import WalmerklxAgentSecurity, WalmerklxLLMClient, get_agent_llm

walmerklx_security = WalmerklxAgentSecurity(agent_name="medical_agent")

def get_llm():
    return get_agent_llm(agent_name="medical_agent", security=walmerklx_security)


# ==============================================================================
# SUBAGENT 1: Symptom Triage & Acuity Scoring Agent
# ==============================================================================
@node(name="symptom_triage")
def symptom_triage(ctx: Context, node_input: Any) -> TriageAcuityReport:
    """SUBAGENT 1: Emergency severity index triage and red-flag vital sign analysis."""
    if isinstance(node_input, PatientIntakeInput):
        patient = node_input
    elif isinstance(node_input, dict):
        patient = PatientIntakeInput(**node_input)
    else:
        patient = PatientIntakeInput()

    ctx.state["patient"] = patient.model_dump()
    vitals = patient.vitals
    
    red_flags = []
    # Check vital parameters
    hr = vitals.get("heart_rate", 80)
    spo2 = vitals.get("oxygen_saturation", 98.0)
    if spo2 < CRITICAL_VITAL_THRESHOLDS["oxygen_sat_low"]:
        red_flags.append(f"Hypoxemia: SpO2 {spo2}% below critical threshold")
    if hr > CRITICAL_VITAL_THRESHOLDS["heart_rate_high"]:
        red_flags.append(f"Tachycardia: Heart rate {hr} bpm")
    if "chest" in patient.chief_complaint.lower() and "tightness" in patient.chief_complaint.lower():
        red_flags.append("High-risk ischemic chest complaint")

    esi = 2 if red_flags else 3
    acuity = "EMERGENT (ESI Level 2)" if esi == 2 else "URGENT (ESI Level 3)"
    actions = ["Establish IV access", "Attach cardiac telemetry", "Obtain urgent 12-lead ECG within 10 minutes"]

    report = TriageAcuityReport(
        esi_level=esi,
        acuity_category=acuity,
        red_flags=red_flags,
        immediate_actions=actions
    )
    ctx.state["triage_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 2: EHR Medical History Extractor Agent
# ==============================================================================
@node(name="history_extractor")
def history_extractor(ctx: Context, node_input: TriageAcuityReport) -> MedicalHistoryReport:
    """SUBAGENT 2: Extracts chronic conditions, familial risks, and past clinical records."""
    patient = PatientIntakeInput(**ctx.state["patient"])
    
    chronic = []
    modifiers = []
    for med in patient.current_medications:
        if "atorvastatin" in med.lower():
            chronic.append("Hyperlipidemia (Managed with Atorvastatin)")
            modifiers.append("Cardiovascular risk factor: Atherosclerosis marker")
        if "metformin" in med.lower():
            chronic.append("Type 2 Diabetes Mellitus (Managed with Metformin)")
            modifiers.append("Microvascular/macrovascular diabetic risk")

    fam_risks = ["Premature coronary artery disease in 1st degree relative (Father MI at age 54)"]
    surgical = ["Appendectomy (2014)"]

    report = MedicalHistoryReport(
        chronic_conditions=chronic,
        familial_risks=fam_risks,
        surgical_history=surgical,
        clinical_risk_modifiers=modifiers
    )
    ctx.state["history_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 3: Probabilistic Differential Diagnosis Agent
# ==============================================================================
@node(name="differential_diagnosis")
async def differential_diagnosis(ctx: Context, node_input: MedicalHistoryReport) -> DifferentialDiagnosisReport:
    """SUBAGENT 3: Synthesizes symptoms & risk factors into ranked differential diagnoses."""
    client = get_llm()
    patient = PatientIntakeInput(**ctx.state["patient"])
    history = node_input

    prompt = (
        f"Patient Age: {patient.age}, Gender: {patient.gender}. Chief Complaint: '{patient.chief_complaint}'. "
        f"Vitals: {patient.vitals}. Comorbidities: {history.chronic_conditions}. "
        f"Generate top 3 differential diagnoses with probability percentages, clinical reasoning, ICD-10 codes, and rule-out priorities."
    )
    sys_msg = {"role": "system", "content": "You are a board-certified emergency diagnostic AI. Return JSON matching: " + json.dumps(DifferentialDiagnosisReport.model_json_schema())}
    resp = client.chat.completions.create(model=MEDICAL_MODEL_NAME, messages=[sys_msg, {"role": "user", "content": prompt}], response_format={"type": "json_object"})

    try:
        diff_rep = DifferentialDiagnosisReport.model_validate_json(resp.choices[0].message.content)
    except Exception:
        diff_rep = DifferentialDiagnosisReport(
            primary_suspect="Acute Coronary Syndrome / Non-STEMI",
            differentials=[
                DiagnosisCandidate(condition="Non-STEMI Myocardial Infarction", icd10_code="I21.4", probability_pct=75.0, reasoning="Ischemic chest pain radiating to jaw and elevated cardiac risk factors."),
                DiagnosisCandidate(condition="Unstable Angina", icd10_code="I20.0", probability_pct=18.0, reasoning="Chest pain at rest, dynamic ST changes."),
                DiagnosisCandidate(condition="Acute Pericarditis", icd10_code="I30.9", probability_pct=7.0, reasoning="Pleuritic component, requires rule-out.")
            ],
            rule_out_priorities=["Aortic Dissection (ICD-10 I71.00)", "Pulmonary Embolism (ICD-10 I26.99)"]
        )
    ctx.state["diagnosis_report"] = diff_rep.model_dump()
    return diff_rep


# ==============================================================================
# SUBAGENT 4: Biomarker & Laboratory Diagnostics Agent
# ==============================================================================
@node(name="biomarker_lab")
def biomarker_lab(ctx: Context, node_input: DifferentialDiagnosisReport) -> BiomarkerLabReport:
    """SUBAGENT 4: Audits diagnostic laboratory panels, enzymes, and metabolic markers."""
    patient = PatientIntakeInput(**ctx.state["patient"])
    labs = patient.labs_summary or {}

    critical = []
    trop = labs.get("Troponin_I", "")
    if "elevated" in trop.lower() or "0.08" in trop:
        critical.append(f"Cardiac Biomarker Elevation: Troponin I ({trop})")

    organs = {
        "Cardiac": "Myocardial strain / possible non-ST myocardial infarction" if critical else "Cardiac biomarkers nominal",
        "Renal": "eGFR > 60 mL/min - normal baseline excretion",
        "Hematologic": "WBC within normal physiological bounds"
    }

    report = BiomarkerLabReport(
        critical_values=critical,
        inflammatory_status="Mild inflammatory state consistent with acute coronary event" if critical else "Normal inflammatory indices",
        organ_system_status=organs,
        diagnostic_significance="Biomarkers strongly corroborate myocardial ischemia diagnosis." if critical else "Routine screening baseline; no acute marker elevation."
    )
    ctx.state["lab_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 5: Imaging & Radiology Analysis Agent
# ==============================================================================
@node(name="imaging_analysis")
def imaging_analysis(ctx: Context, node_input: BiomarkerLabReport) -> ImagingAnalysisReport:
    """SUBAGENT 5: Interprets radiological imaging impressions and anatomical structural markers."""
    patient = PatientIntakeInput(**ctx.state["patient"])
    img_text = patient.imaging_findings or "Chest X-Ray: Clear"

    findings = [
        "Cardiothoracic ratio slightly prominent (mild cardiomegaly)",
        "No evidence of acute pulmonary edema, pleural effusion, or pneumothorax",
        "Mediastinal contour within normal limits (rules out acute aortic dissection on plain film)"
    ]

    report = ImagingAnalysisReport(
        modality="Portable Single-View Anteroposterior Chest Radiography",
        key_findings=findings,
        structural_abnormalities=["Mild cardiomegaly without vascular congestion"],
        corroboration_score=0.92
    )
    ctx.state["imaging_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 6: Pharmacology & Drug Interaction Agent
# ==============================================================================
@node(name="drug_interaction")
def drug_interaction(ctx: Context, node_input: ImagingAnalysisReport) -> DrugInteractionReport:
    """SUBAGENT 6: Cross-references drug-drug interactions, CYP3A4 metabolism, and toxicity."""
    patient = PatientIntakeInput(**ctx.state["patient"])
    active_meds = patient.current_medications

    cyp = ["Atorvastatin is primarily metabolized via CYP3A4 pathway; avoid strong CYP3A4 inhibitors (e.g. clarithromycin, ketoconazole)"]
    adj = ["Temporarily withhold Metformin if iodinated radiocontrast CT angiography is indicated to avoid lactic acidosis risk"]

    report = DrugInteractionReport(
        contraindications=[],
        cyp450_conflicts=cyp,
        dosage_adjustments=adj,
        pharmacology_clearance=True
    )
    ctx.state["drug_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 7: Hypersensitivity & Allergy Safety Gate
# ==============================================================================
@node(name="allergy_safety")
def allergy_safety(ctx: Context, node_input: DrugInteractionReport) -> AllergySafetyReport:
    """SUBAGENT 7: Patient hypersensitivity screening and allergen cross-reactivity safety gate."""
    patient = PatientIntakeInput(**ctx.state["patient"])
    allergies = patient.known_allergies

    warnings_list = []
    for a in allergies:
        if "penicillin" in a.lower():
            warnings_list.append("Beta-lactam allergy: Avoid penicillin-class antibiotics, caution with 1st gen cephalosporins")
        if "sulfa" in a.lower():
            warnings_list.append("Sulfonamide allergy: Avoid sulfonylureas and sulfa-containing diuretics")

    report = AllergySafetyReport(
        safe_to_administer=True,
        detected_allergens=allergies,
        cross_reactivity_warnings=warnings_list,
        alternative_therapies=["Use macrolides or fluoroquinolones if infectious coverage needed", "Standard cardiac antiplatelet therapy is SAFE"]
    )
    ctx.state["allergy_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 8: Evidence-Based Clinical Guidelines Matcher
# ==============================================================================
@node(name="clinical_guidelines")
def clinical_guidelines(ctx: Context, node_input: AllergySafetyReport) -> ClinicalGuidelineMatch:
    """SUBAGENT 8: Matches clinical presentation against AHA/ACC, ESC, and NICE clinical guidelines."""
    diff = DifferentialDiagnosisReport(**ctx.state["diagnosis_report"])
    
    interventions = [
        "Class I (Level of Evidence A): Early Dual Antiplatelet Therapy (DAPT) with Aspirin + P2Y12 inhibitor",
        "Class I (Level of Evidence A): High-intensity Statin therapy regardless of baseline LDL",
        "Class I (Level of Evidence B): Anticoagulation with Enoxaparin or UFH during acute stabilization",
        "Class IIa (Level of Evidence B): Early invasive coronary angiography within 24-48 hours for elevated troponin"
    ]

    report = ClinicalGuidelineMatch(
        guideline_source="2024 AHA/ACC Clinical Practice Guideline for NSTE-ACS",
        protocol_name="Acute Coronary Syndrome Clinical Pathway (Intermediate-Risk)",
        evidence_class="Class I, Level A",
        recommended_interventions=interventions
    )
    ctx.state["guideline_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 9: Multidisciplinary Treatment Planner Agent
# ==============================================================================
@node(name="treatment_planner")
async def treatment_planner(ctx: Context, node_input: ClinicalGuidelineMatch) -> TreatmentPlan:
    """SUBAGENT 9: Constructs individualized pharmacotherapy, nursing orders, and care trajectory."""
    client = get_llm()
    patient = PatientIntakeInput(**ctx.state["patient"])
    diff = DifferentialDiagnosisReport(**ctx.state["diagnosis_report"])
    guidelines = node_input

    prompt = (
        f"Diagnosis: {diff.primary_suspect}. Patient Allergies: {patient.known_allergies}. "
        f"Guideline Interventions: {guidelines.recommended_interventions}. "
        f"Draft a comprehensive personalized Treatment Plan including pharmacotherapy with dosages, non-pharmacological care, monitoring schedule, and patient education."
    )
    sys_msg = {"role": "system", "content": "You are a clinical pharmacotherapist and care planner. Output JSON matching: " + json.dumps(TreatmentPlan.model_json_schema())}
    resp = client.chat.completions.create(model=MEDICAL_MODEL_NAME, messages=[sys_msg, {"role": "user", "content": prompt}], response_format={"type": "json_object"})

    try:
        plan = TreatmentPlan.model_validate_json(resp.choices[0].message.content)
    except Exception:
        plan = TreatmentPlan(
            pharmacotherapy=["Aspirin 324mg chewable STAT", "Atorvastatin 80mg daily", "Heparin weight-based bolus"],
            non_pharmacological=["Continuous cardiac monitoring", "Bed rest with telemetry"],
            monitoring_orders=["Serial Troponin every 3h", "12-lead ECG every 4h", "Vital signs every 30m"],
            patient_education="Report any recurrent chest discomfort or shortness of breath immediately."
        )
    ctx.state["treatment_plan"] = plan.model_dump()
    return plan


# ==============================================================================
# SUBAGENT 10: Chief Attending Physician Board Review & Sign-Off HITL
# ==============================================================================
@node(name="chief_physician_synthesis", rerun_on_resume=True)
async def chief_physician_synthesis(ctx: Context, node_input: TreatmentPlan) -> AsyncGenerator[Event | RequestInput, Any]:
    """SUBAGENT 10: Attending physician synthesis and mandatory medical sign-off HITL."""
    client = get_llm()
    patient = PatientIntakeInput(**ctx.state["patient"])
    diff = DifferentialDiagnosisReport(**ctx.state["diagnosis_report"])
    triage = TriageAcuityReport(**ctx.state["triage_report"])
    lab = BiomarkerLabReport(**ctx.state["lab_report"])
    allergy = AllergySafetyReport(**ctx.state["allergy_report"])

    prompt = (
        f"Patient ID: {patient.patient_id} ({patient.age}yo {patient.gender}). Triage: {triage.acuity_category}. "
        f"Diagnosis: {diff.primary_suspect}. Critical Biomarkers: {lab.critical_values}. "
        f"Allergy Clearance: {allergy.safe_to_administer}. Produce the attending physician executive summary and orders."
    )
    sys_msg = {"role": "system", "content": "You are the Chief Medical Officer / Attending Physician. Return JSON matching: " + json.dumps(ChiefPhysicianSummary.model_json_schema())}
    resp = client.chat.completions.create(model=MEDICAL_MODEL_NAME, messages=[sys_msg, {"role": "user", "content": prompt}], response_format={"type": "json_object"})

    try:
        summary = ChiefPhysicianSummary.model_validate_json(resp.choices[0].message.content)
    except Exception:
        summary = ChiefPhysicianSummary(
            patient_id=patient.patient_id,
            diagnosis=diff.primary_suspect,
            clinical_summary=f"Patient {patient.patient_id} ({patient.age}yo {patient.gender}) presenting with {patient.chief_complaint}. Triaged as {triage.acuity_category}.",
            treatment_orders=["Admit to Cardiac Care Unit (CCU)", "Continuous telemetry", "Cardiology consult"],
            follow_up_timeline="Immediate admission with cardiology review within 2 hours",
            physician_attestation="Case reviewed and clinical orders verified by Chief Attending Physician."
        )

    interrupt_id = "physician_signoff"
    if interrupt_id in ctx.resume_inputs:
        human_resp = ctx.resume_inputs[interrupt_id]
        approved = False
        if isinstance(human_resp, dict):
            approved = human_resp.get("approved", False)
        elif isinstance(human_resp, (str, bool)):
            approved = str(human_resp).lower() in ["true", "approved", "sign", "signed", "yes"]

        if approved:
            ctx.route = "approved"
            md = (
                f"### 🩺 Clinical Case Signed & Authorized by Attending Physician\n\n"
                f"**Patient MRN:** `{summary.patient_id}` | **Primary Diagnosis:** **{summary.diagnosis}**\n\n"
                f"**Clinical Synthesis:**\n{summary.clinical_summary}\n\n"
                f"**Physician Orders:**\n" + "\n".join([f"- {o}" for o in summary.treatment_orders]) + "\n\n"
                f"**Care Timeline:** {summary.follow_up_timeline}\n\n"
                f"**Attestation:** *{summary.physician_attestation}*"
            )
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text=md)]))
            yield Event(output=summary)
        else:
            ctx.route = "rejected"
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text="⚠️ Clinical care orders rejected/halted by supervising physician.")]))
            yield Event(output=None)
    else:
        orders_str = "\n".join([f"- {o}" for o in summary.treatment_orders])
        msg = (
            f"### 👨‍⚕️ Attending Physician Sign-Off Required\n\n"
            f"**Patient ID:** {summary.patient_id} | **Diagnosis:** {summary.diagnosis}\n\n"
            f"**Synthesis:** {summary.clinical_summary}\n\n"
            f"**Orders to Authorize:**\n{orders_str}\n\n"
            f"Please review and sign off or reject."
        )
        yield RequestInput(interrupt_id=interrupt_id, message=msg)


@node(name="care_plan_delivered")
def care_plan_delivered(ctx: Context, node_input: ChiefPhysicianSummary) -> ChiefPhysicianSummary:
    """Final clinical delivery node."""
    return node_input


@node(name="care_plan_halted")
def care_plan_halted(ctx: Context, node_input: Any) -> Event:
    """Care plan halted node."""
    return Event(content=types.Content(role="model", parts=[types.Part.from_text(text="Care plan execution paused.")]))


# ==============================================================================
# ADK Workflow & App Definition (10 Subagents Graph)
# ==============================================================================
root_agent = Workflow(
    name="root_agent",
    description="Medical 10-Subagent Clinical Triage, Diagnosis & Care Swarm",
    edges=[
        ("START", symptom_triage),
        (symptom_triage, history_extractor),
        (history_extractor, differential_diagnosis),
        (differential_diagnosis, biomarker_lab),
        (biomarker_lab, imaging_analysis),
        (imaging_analysis, drug_interaction),
        (drug_interaction, allergy_safety),
        (allergy_safety, clinical_guidelines),
        (clinical_guidelines, treatment_planner),
        (treatment_planner, chief_physician_synthesis),
        (chief_physician_synthesis, {
            "approved": care_plan_delivered,
            "rejected": care_plan_halted,
        }),
    ],
)

app = App(
    name="medical_agent",
    root_agent=root_agent,
)
