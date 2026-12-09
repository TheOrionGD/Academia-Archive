import os

DEVSECOPS_MODEL_NAME = os.getenv("DEVSECOPS_MODEL", os.getenv("DEFAULT_LLM_MODEL", "gemini-3.5-flash-lite"))
MAX_PERMISSIBLE_CRITICAL_CVES = int(os.getenv("MAX_PERMISSIBLE_CRITICAL_CVES", "0"))
ENFORCE_SBOM_SIGNING = os.getenv("ENFORCE_SBOM_SIGNING", "true").lower() == "true"
