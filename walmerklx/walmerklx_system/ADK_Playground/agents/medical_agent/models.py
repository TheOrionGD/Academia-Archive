"""Pydantic data models for the 10-subagent Medical Swarm."""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class PatientIntakeInput(BaseModel):
    """Patient clinical intake data."""
    patient_id: str = Field(default="PT-88219", description="Patient MRN or identifier.")
    age: int = Field(default=52, description="Age in years.")
    gender: str = Field(default="Male", description="Biological sex.")
    chief_complaint: str = Field(
        default="Substernal chest tightness radiating to left shoulder with mild dyspnea for 2 hours.",
        description="Patient's primary stated complaint."
    )
    vitals: Dict[str, Any] = Field(
        default_factory=lambda: {
            "blood_pressure": "145/92",
            "heart_rate": 96,
            "oxygen_saturation": 96.0,
            "temperature_f": 98.6,
            "respiratory_rate": 18
        },
        description="Current bedside vital signs."
    )
    known_allergies: List[str] = Field(
        default_factory=lambda: ["Penicillin", "Sulfa drugs"],
        description="Documented drug and substance allergies."
    )
    current_medications: List[str] = Field(
        default_factory=lambda: ["Atorvastatin 20mg daily", "Metformin 500mg BID"],
        description="Active outpatient medications."
    )
    labs_summary: Optional[Dict[str, Any]] = Field(
        default_factory=lambda: {
            "Troponin_I": "0.08 ng/mL (Borderline/Elevated)",
            "WBC": "8.5 k/uL (Normal)",
            "eGFR": "78 mL/min/1.73m2 (Adequate renal function)",
            "Potassium": "4.2 mmol/L (Normal)"
        }
    )
    imaging_findings: Optional[str] = Field(
        default="Chest X-Ray: No acute pulmonary infiltrates or pneumothorax. Mild cardiomegaly."
    )
    is_test: bool = Field(default=False)


class TriageAcuityReport(BaseModel):
    """Subagent 1: Emergency severity index triage report."""
    esi_level: int  # 1 (Resuscitation) to 5 (Non-urgent)
    acuity_category: str
    red_flags: List[str]
    immediate_actions: List[str]


class MedicalHistoryReport(BaseModel):
    """Subagent 2: EHR past history extraction."""
    chronic_conditions: List[str]
    familial_risks: List[str]
    surgical_history: List[str]
    clinical_risk_modifiers: List[str]


class DiagnosisCandidate(BaseModel):
    condition: str
    probability_pct: float
    reasoning: str
    icd10_code: str


class DifferentialDiagnosisReport(BaseModel):
    """Subagent 3: Differential diagnosis ranking."""
    primary_suspect: str
    differentials: List[DiagnosisCandidate]
    rule_out_priorities: List[str]


class BiomarkerLabReport(BaseModel):
    """Subagent 4: Laboratory biomarker analytics."""
    critical_values: List[str]
    inflammatory_status: str
    organ_system_status: Dict[str, str]  # Cardiac, Renal, Hepatic
    diagnostic_significance: str


class ImagingAnalysisReport(BaseModel):
    """Subagent 5: Imaging and radiology analysis."""
    modality: str
    key_findings: List[str]
    structural_abnormalities: List[str]
    corroboration_score: float  # 0.0 to 1.0 alignment with clinical picture


class DrugInteractionReport(BaseModel):
    """Subagent 6: Pharmacology and CYP450 interaction analysis."""
    contraindications: List[str]
    cyp450_conflicts: List[str]
    dosage_adjustments: List[str]
    pharmacology_clearance: bool


class AllergySafetyReport(BaseModel):
    """Subagent 7: Anaphylaxis and hypersensitivity gate."""
    safe_to_administer: bool
    detected_allergens: List[str]
    cross_reactivity_warnings: List[str]
    alternative_therapies: List[str]


class ClinicalGuidelineMatch(BaseModel):
    """Subagent 8: Evidence-based clinical guidelines matching."""
    guideline_source: str  # AHA/ACC, NICE, CDC, WHO
    protocol_name: str
    evidence_class: str  # Class I, IIa, IIb
    recommended_interventions: List[str]


class TreatmentPlan(BaseModel):
    """Subagent 9: Detailed clinical management plan."""
    pharmacotherapy: List[str]
    non_pharmacological: List[str]
    monitoring_orders: List[str]
    patient_education: str


class ChiefPhysicianSummary(BaseModel):
    """Subagent 10: Attending physician synthesis for sign-off."""
    patient_id: str
    diagnosis: str
    clinical_summary: str
    treatment_orders: List[str]
    follow_up_timeline: str
    physician_attestation: str
