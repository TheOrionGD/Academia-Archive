import os

MEDICAL_MODEL_NAME = os.getenv("MEDICAL_MODEL", os.getenv("DEFAULT_LLM_MODEL", "gemini-3.5-flash-lite"))
DEFAULT_TRIAGE_SCALE = os.getenv("DEFAULT_TRIAGE_SCALE", "ESI")  # Emergency Severity Index (1 to 5)
MAX_DIAGNOSES_COUNT = int(os.getenv("MAX_DIAGNOSES_COUNT", "4"))
CRITICAL_VITAL_THRESHOLDS = {
    "systolic_bp_high": 180,
    "systolic_bp_low": 90,
    "heart_rate_high": 120,
    "heart_rate_low": 50,
    "oxygen_sat_low": 92.0,
    "temp_f_high": 103.0,
}
