import os

LEGAL_MODEL_NAME = os.getenv("LEGAL_MODEL", os.getenv("DEFAULT_LLM_MODEL", "gemini-3.5-flash-lite"))
DEFAULT_JURISDICTION = os.getenv("DEFAULT_JURISDICTION", "US-DE / EU-GDPR")
STRICT_COMPLIANCE_MODE = os.getenv("STRICT_COMPLIANCE_MODE", "true").lower() == "true"
