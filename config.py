import os
from dotenv import load_dotenv

load_dotenv()

# API
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
MODEL = os.getenv("MODEL", "google/gemma-4-31b-it")
BASE_URL = os.getenv("BASE_URL", "https://openrouter.ai/api/v1")

# Agent behavior
THINK_INTERVAL = float(os.getenv("THINK_INTERVAL", "2.5"))
MAX_HISTORY = int(os.getenv("MAX_HISTORY", "6"))

# Capture settings
CAPTURE_MONITOR = int(os.getenv("CAPTURE_MONITOR", "1"))
MAX_IMAGE_SIZE = int(os.getenv("MAX_IMAGE_SIZE", "1280"))
PREFER_ROBLOX_WINDOW = os.getenv("PREFER_ROBLOX_WINDOW", "true").lower() in ("1", "true", "yes")

# Safety
EMERGENCY_STOP_KEY = os.getenv("EMERGENCY_STOP_KEY", "f8").lower()
DRY_RUN = os.getenv("DRY_RUN", "false").lower() in ("1", "true", "yes")  # if true, never move mouse/keyboard
