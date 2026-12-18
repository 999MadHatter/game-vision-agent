import requests
import json
import time
from config import API_KEY, MODEL, BASE_URL, PROVIDER
from profiles import get_profile, save_learned_profile
from usage import tracker

BASE_SYSTEM_PROMPT = """You are an AI agent that plays Roblox games by looking at screenshots and controlling mouse + keyboard.

The game world is DYNAMIC. Enemy positions, NPCs, loot, and UI change between steps.
Always re-evaluate what you see NOW. Do not assume things are still where they were.

You receive:
1. High-level instructions from the human
2. A screenshot of the current game view
3. Recent history of your previous thoughts and actions
4. Optional game-profile guidance

Respond with ONLY a valid JSON object in this exact format (no markdown, no extra text):

{
  "observation": "What matters in THIS frame (positions, threats, UI)",
  "thought": "Reasoning for the next action given the current frame",
  "scene_stability": "stable" | "changing" | "combat",
  "action": {
    "type": "click" | "move" | "key" | "key_down" | "key_up" | "hold_key" | "type" | "scroll" | "wait" | "none",
    "x": 0,
    "y": 0,
    "key": "",
    "text": "",
    "amount": 0,
    "seconds": 0.5
  },
  "new_profile": null
}

scene_stability:
- "stable" = menus, standing still, little movement
- "changing" = exploration, moving world, mild activity
- "combat" = fighting, dodging, fast threats

new_profile (optional):
If this game does not fit existing profiles and you have learned useful patterns,
you MAY propose a new profile once in a while:
{
  "name": "ShortName",
  "description": "One line",
  "extra_prompt": "Guidance for future sessions of this game type",
  "default_instructions": "Default user instruction for this profile"
}
Otherwise set "new_profile": null.

Action guide:
- click / move: coordinates are in the screenshot (top-left is 0,0)
- hold_key: best for walking (e.g. W for 0.6–1.5s)
- Prefer short reactive actions when scene_stability is "combat" or "changing"
- Never invent UI that is not visible
"""


def ask_brain(
    image_b64: str,
    instructions: str,
    history: list[str] | None = None,
    profile_name: str = "General",
) -> dict:
    if not API_KEY:
        return {
            "observation": "No API key set",
            "thought": f"Set {'GEMINI_API_KEY' if PROVIDER == 'gemini' else 'OPENROUTER_API_KEY'} in .env",
            "scene_stability": "stable",
            "action": {"type": "none"},
            "new_profile": None,
        }

    profile = get_profile(profile_name)
    extra = (profile.get("extra_prompt") or "").strip()
    system_prompt = BASE_SYSTEM_PROMPT
    if extra:
        system_prompt += "\n\nGame profile guidance:\n" + extra

    history_text = ""
    if history:
        history_text = "Recent history (oldest → newest):\n" + "\n".join(history[-8:]) + "\n\n"

    user_content = [
        {
            "type": "text",
            "text": (
                f"{history_text}"
                f"Current instructions:\n{instructions}\n\n"
                f"Re-evaluate THIS screenshot. Things may have moved. "
                f"Pick the single best next action."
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
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    if PROVIDER == "openrouter":
        headers["HTTP-Referer"] = "https://github.com/999MadHatter/roblox-ai-agent"
        headers["X-Title"] = "Roblox AI Agent"

    payload = {
        "model": MODEL,
        "messages": messages,
        "max_tokens": 800,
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

            # Defaults
            result.setdefault("action", {"type": "none"})
            result.setdefault("thought", "No thought provided")
            result.setdefault("observation", "")
            result.setdefault("scene_stability", "changing")
            result.setdefault("new_profile", None)

            # Persist learned profile if proposed
            np = result.get("new_profile")
            if isinstance(np, dict) and np.get("name"):
                ok = save_learned_profile(
                    name=str(np.get("name", "")),
                    description=str(np.get("description", "")),
                    extra_prompt=str(np.get("extra_prompt", "")),
                    default_instructions=str(np.get("default_instructions", "")),
                )
                if ok:
                    result["thought"] += f" | [Saved new profile: {np.get('name')}]"

            tracker.record_success(had_image=True)
            return result

        except Exception as e:
            print(f"[brain] Attempt {attempt + 1} failed: {e}")
            tracker.record_error()
            time.sleep(1.2)

    return {
        "observation": "Model call failed after retries",
        "thought": "Could not get a valid response from the vision model",
        "scene_stability": "stable",
        "action": {"type": "none"},
        "new_profile": None,
    }
