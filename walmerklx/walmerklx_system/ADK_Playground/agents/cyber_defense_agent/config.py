import os

CYBER_MODEL_NAME = os.getenv("CYBER_MODEL", os.getenv("DEFAULT_LLM_MODEL", "gemini-3.5-flash-lite"))
DEFAULT_THREAT_THRESHOLD = float(os.getenv("DEFAULT_THREAT_THRESHOLD", "75.0"))
AUTO_CONTAINMENT_ENABLED = os.getenv("AUTO_CONTAINMENT", "true").lower() == "true"
