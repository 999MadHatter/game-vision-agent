import requests
import json
import time
from config import OPENROUTER_API_KEY, MODEL, BASE_URL

SYSTEM_PROMPT = """You are an AI agent that plays Roblox games by looking at screenshots and controlling mouse + keyboard.

You receive:
1. High-level instructions from the human
2. A screenshot of the current game view
3. Recent history of your previous thoughts and actions

Your job is to make steady progress toward the instructions.

Respond with ONLY a valid JSON object in this exact format (no markdown, no extra text):

{
  "observation": "Brief description of what you see that matters right now",
  "thought": "Your reasoning: what the goal is, what the best next step is, and why",
  "action": {
    "type": "click" | "move" | "key" | "key_down" | "key_up" | "type" | "scroll" | "wait" | "none",
    "x": 0,
    "y": 0,
    "key": "",
    "text": "",
    "amount": 0,
    "seconds": 0.5
  }
}

Rules:
- Coordinates (x, y) are absolute screen coordinates of the captured region.
- Prefer simple reliable actions over complex ones.
- If you need to hold a movement key (W/A/S/D), use key_down, then later key_up.
- If nothing useful can be done yet, use type "wait" or "none".
- Never invent UI elements that are not clearly visible.
- Keep observations and thoughts concise but useful.
"""


def ask_brain(image_b64: str, instructions: str, history: list[str] = None) -> dict:
    """Call the vision model and return a parsed action dict."""
    if not OPENROUTER_API_KEY:
        return {
            "observation": "No API key set",
            "thought": "Please set OPENROUTER_API_KEY in your .env file",
            "action": {"type": "none"}
        }

    history_text = ""
    if history:
        history_text = "Recent history (oldest to newest):\n" + "\n".join(history[-6:]) + "\n\n"

    user_content = [
        {
            "type": "text",
            "text": f"{history_text}Current instructions from the human:\n{instructions}\n\nLook at the screenshot and decide the single best next action."
        },
        {
            "type": "image_url",
            "image_url": {
                "url": f"data:image/jpeg;base64,{image_b64}"
            }
        }
    ]

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content}
    ]

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/999MadHatter/roblox-ai-agent",
        "X-Title": "Roblox AI Agent"
    }

    payload = {
        "model": MODEL,
        "messages": messages,
        "max_tokens": 700,
        "temperature": 0.25
    }

    for attempt in range(3):
        try:
            response = requests.post(
                f"{BASE_URL}/chat/completions",
                headers=headers,
                json=payload,
                timeout=45
            )
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"].strip()

            # Clean common markdown wrappers
            if content.startswith("```json"):
                content = content[7:]
            elif content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()

            result = json.loads(content)

            # Ensure required keys exist
            if "action" not in result:
                result["action"] = {"type": "none"}
            if "thought" not in result:
                result["thought"] = "No thought provided"
            if "observation" not in result:
                result["observation"] = ""

            return result

        except Exception as e:
            print(f"[brain] Attempt {attempt+1} failed: {e}")
            time.sleep(1.2)

    return {
        "observation": "Model call failed after retries",
        "thought": "Could not get a valid response from the vision model",
        "action": {"type": "none"}
    }
