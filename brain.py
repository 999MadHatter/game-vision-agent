import requests
import json
import base64
from config import OPENROUTER_API_KEY, MODEL, BASE_URL


SYSTEM_PROMPT = """You are an AI agent controlling a Roblox game on the user's computer.
You can see the current screenshot and must decide the next action.

You will receive:
- The current high-level instructions from the user
- A screenshot of the game
- Recent history (optional)

Respond ONLY with a valid JSON object in this exact format:
{
  "thought": "Your step-by-step reasoning about what you see and what you should do",
  "observation": "Short description of the important things visible on screen",
  "action": {
    "type": "click" | "key" | "key_down" | "key_up" | "type" | "scroll" | "wait" | "none",
    "x": 123,          // only for click/move
    "y": 456,
    "key": "w",        // only for key actions
    "text": "hello",   // only for type
    "amount": -3,      // only for scroll
    "seconds": 1.0     // only for wait
  }
}

Rules:
- Always think carefully before acting.
- Prefer simple, reliable actions.
- If you are unsure, use type "none" or a short wait.
- Coordinates are absolute screen coordinates.
- Never invent UI elements that are not visible.
"""


def ask_brain(image_b64: str, instructions: str, history: list[str] = None) -> dict:
    """
    Send screenshot + instructions to the vision model and return parsed response.
    """
    if not OPENROUTER_API_KEY:
        return {
            "thought": "No API key configured. Please set OPENROUTER_API_KEY in .env",
            "observation": "Cannot see the screen without a model.",
            "action": {"type": "none"}
        }

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": f"Current instructions from user:\n{instructions}\n\nWhat should I do next?"
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{image_b64}"
                    }
                }
            ]
        }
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
        "max_tokens": 800,
        "temperature": 0.3
    }

    try:
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]

        # Try to extract JSON from the response
        content = content.strip()
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()

        result = json.loads(content)
        return result

    except Exception as e:
        return {
            "thought": f"Error talking to the model: {str(e)}",
            "observation": "Failed to get a response.",
            "action": {"type": "none"}
        }
