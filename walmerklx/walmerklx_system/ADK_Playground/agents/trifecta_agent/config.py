import os

MODEL_NAME = os.getenv("TRIFECTA_MODEL", os.getenv("DEFAULT_LLM_MODEL", "gemini-3.5-flash-lite"))
WEAKNESS_THRESHOLD = float(os.getenv("WEAKNESS_THRESHOLD", "60.0"))
QUIZ_LENGTH = int(os.getenv("QUIZ_LENGTH", "5"))
PLAN_LENGTH = int(os.getenv("PLAN_LENGTH", "7"))
