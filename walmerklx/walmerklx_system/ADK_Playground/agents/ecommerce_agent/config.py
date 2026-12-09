import os

ECOMMERCE_MODEL_NAME = os.getenv("ECOMMERCE_MODEL", os.getenv("DEFAULT_LLM_MODEL", "gemini-3.5-flash-lite"))
DEFAULT_SAFETY_STOCK_BUFFER = float(os.getenv("DEFAULT_SAFETY_STOCK_BUFFER", "0.20"))
MIN_MARGIN_THRESHOLD_PCT = float(os.getenv("MIN_MARGIN_THRESHOLD_PCT", "18.5"))
