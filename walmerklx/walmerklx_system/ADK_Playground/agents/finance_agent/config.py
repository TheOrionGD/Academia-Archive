import os

FINANCE_MODEL_NAME = os.getenv("FINANCE_MODEL", os.getenv("DEFAULT_LLM_MODEL", "gemini-3.5-flash-lite"))
DEFAULT_RISK_TOLERANCE = os.getenv("DEFAULT_RISK_TOLERANCE", "moderate")
VAR_CONFIDENCE_LEVEL = float(os.getenv("VAR_CONFIDENCE_LEVEL", "0.95"))
AML_ANOMALY_THRESHOLD = float(os.getenv("AML_ANOMALY_THRESHOLD", "10000.0"))
