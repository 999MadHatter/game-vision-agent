import os
from dotenv import load_dotenv

load_dotenv()

# API
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
MODEL = os.getenv("MODEL", "qwen/qwen-2.5-vl-7b-instruct")
BASE_URL = os.getenv("BASE_URL", "https://openrouter.ai/api/v1")

# Agent behavior
THINK_INTERVAL = float(os.getenv("THINK_INTERVAL", "2.5"))

# Capture settings
CAPTURE_MONITOR = 1          # 1 = primary monitor
MAX_IMAGE_SIZE = 1280        # max width/height sent to the model

# Safety
EMERGENCY_STOP_KEY = "f8"    # Press this to force stop
