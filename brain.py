import requests
import json
import time
from config import OPENROUTER_API_KEY, MODEL, BASE_URL
from profiles import get_profile
from usage import tracker

BASE_SYSTEM_PROMPT = """You are an AI agent that plays Roblox games by looking at screenshots and controlling mouse + keyboard.

You receive:
1. High-level instructions from the human
2. A screenshot of the current game view (this may be just the Roblox window)
3. Recent history of your previous thoughts and actions
4. Optional game-profile guidance

Your job is to make steady progress toward the instructions.

Respond with ONLY a valid JSON object in this exact format (no markdown, no extra text):

{
  "observation": "Brief description of what you see that matters right now",
  "thought": "Your reasoning: what the goal is, what the best next step is, and why",
  "action": {
    "type": "click" | "move" | "key" | "key_down" | "key_up" | "hold_key" | "type" | "scroll" | "wait" | "none",
    "x": 0,
    "y": 0,
    "key": "",
    "text": "",
    "amount": 0,
    "seconds": 0.5
  }
}

Action guide:
- click / move: x and y are pixel coordinates in the screenshot you received (top-left is 0,0)
- key: quick press (good for space, e, f, etc.)
- hold_key: hold a key for `seconds` (best for walking: hold_key W for 0.8–1.5s)
- key_down / key_up: for longer continuous movement if needed
- wait: pause briefly when something is loading or you need to observe
- none: do nothing this step

Rules:
- Prefer hold_key for movement instead of many tiny key presses.
- Keep actions simple and reliable.
- Never invent UI elements that are not clearly visible.
- If stuck or unsure, use a short wait or none.
"""


def ask_brain(
    image_b64: str,
    instructions: str,
    history: list[str] | None = None,
    profile_name: str = "General",
) -> dict:
    """Call the vision model and return a parsed action dict."""
    if not OPENROUTER_API_KEY:
        return {
            "observation": "No API key set",
            "thought": "Please set OPENROUTER_API_KEY in your .env file",
            "action": {"type": "none"},
        }

    profile = get_profile(profile_name)
    extra = (profile.get("extra_prompt") or "").strip()
    system_prompt = BASE_SYSTEM_PROMPT
    if extra:
        system_prompt += "\n\nGame profile guidance:\n" + extra

    history_text = ""
    if history:
        history_text = "Recent history (oldest to newest):\n" + "\n".join(history[-6:]) + "\n\n"

    user_content = [
        {
            "type": "text",
            "text": (
                f"{history_text}"
                f"Current instructions from the human:\n{instructions}\n\n"
                f"Look at the screenshot and decide the single best next action."
            ),
        },
        {
            "type": "image_url",
            "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"},
        },
    ]

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/999MadHatter/roblox-ai-agent",
        "X-Title": "Roblox AI Agent",
    }

    payload = {
        "model": MODEL,
        "messages": messages,
        "max_tokens": 700,
        "temperature": 0.25,
    }

    for attempt in range(3):
        try:
            response = requests.post(
                f"{BASE_URL}/chat/completions",
                headers=headers,
                json=payload,
                timeout=45,
            )
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"].strip()

            if content.startswith("```json"):
                content = content[7:]
            elif content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()

            result = json.loads(content)

            if "action" not in result:
                result["action"] = {"type": "none"}
            if "thought" not in result:
                result["thought"] = "No thought provided"
            if "observation" not in result:
                result["observation"] = ""

            tracker.record_success(had_image=True)
            return result

        except Exception as e:
            print(f"[brain] Attempt {attempt + 1} failed: {e}")
            tracker.record_error()
            time.sleep(1.2)

    return {
        "observation": "Model call failed after retries",
        "thought": "Could not get a valid response from the vision model",
        "action": {"type": "none"},
    }
