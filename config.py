import os
from dotenv import load_dotenv

load_dotenv()

# Provider: "openrouter" (default) or "gemini"
PROVIDER = os.getenv("PROVIDER", "openrouter").lower().strip()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = os.getenv("MODEL", "google/gemma-4-31b-it")
OPENROUTER_BASE_URL = os.getenv("BASE_URL", "https://openrouter.ai/api/v1")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
GEMINI_BASE_URL = os.getenv(
    "GEMINI_BASE_URL",
    "https://generativelanguage.googleapis.com/v1beta/openai",
)

if PROVIDER == "gemini":
    API_KEY = GEMINI_API_KEY
    MODEL = GEMINI_MODEL
    BASE_URL = GEMINI_BASE_URL
else:
    API_KEY = OPENROUTER_API_KEY
    MODEL = OPENROUTER_MODEL
    BASE_URL = OPENROUTER_BASE_URL

# Agent behavior
THINK_INTERVAL = float(os.getenv("THINK_INTERVAL", "2.5"))
ADAPTIVE_MODE = os.getenv("ADAPTIVE_MODE", "true").lower() in ("1", "true", "yes")
FAST_INTERVAL = float(os.getenv("FAST_INTERVAL", "1.2"))
SLOW_INTERVAL = float(os.getenv("SLOW_INTERVAL", "3.0"))
MAX_HISTORY = int(os.getenv("MAX_HISTORY", "8"))

# Capture — works for ANY game window
CAPTURE_MONITOR = int(os.getenv("CAPTURE_MONITOR", "1"))
MAX_IMAGE_SIZE = int(os.getenv("MAX_IMAGE_SIZE", "1280"))
# Comma-separated substrings matched against window titles (case-insensitive)
# Examples: "Roblox" | "Roblox,Minecraft,Notepad" | "Chrome"
WINDOW_TITLE_MATCH = os.getenv("WINDOW_TITLE_MATCH", "Roblox")
# If true, try to find a matching window; else always use full monitor
PREFER_GAME_WINDOW = os.getenv("PREFER_GAME_WINDOW", "true").lower() in ("1", "true", "yes")

# Safety
EMERGENCY_STOP_KEY = os.getenv("EMERGENCY_STOP_KEY", "f8").lower()
DRY_RUN = os.getenv("DRY_RUN", "false").lower() in ("1", "true", "yes")
