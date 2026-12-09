import os

SMART_CITY_MODEL_NAME = os.getenv("SMART_CITY_MODEL", os.getenv("DEFAULT_LLM_MODEL", "gemini-3.5-flash-lite"))
GRID_STABILITY_TARGET_HZ = float(os.getenv("GRID_STABILITY_TARGET_HZ", "60.0"))
EMERGENCY_ROUTING_PREEMPTION = os.getenv("EMERGENCY_ROUTING_PREEMPTION", "true").lower() == "true"
