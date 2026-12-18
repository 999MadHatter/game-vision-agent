import os
from dotenv import load_dotenv

load_dotenv()

# API
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
MODEL = os.getenv("MODEL", "google/gemma-4-31b-it")
BASE_URL = os.getenv("BASE_URL", "https://openrouter.ai/api/v1")

# Agent behavior
THINK_INTERVAL = float(os.getenv("THINK_INTERVAL", "2.5"))
MAX_HISTORY = 6          # how many previous steps to keep in context

# Capture settings
CAPTURE_MONITOR = 1      # fallback if window not found
MAX_IMAGE_SIZE = 1280    # longest side sent to the model
PREFER_ROBLOX_WINDOW = True

# Safety
EMERGENCY_STOP_KEY = "f8"
