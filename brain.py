from __future__ import annotations

import json
import re
import time

import requests

from config import API_KEY, MODEL, BASE_URL, PROVIDER
from profiles import get_profile, save_learned_profile
from usage import tracker

BASE_SYSTEM_PROMPT = """You are a vision-based game agent. You look at screenshots of a game (any game) and control mouse + keyboard.

The game world is DYNAMIC. Enemy positions, NPCs, loot, and UI change between steps.
Always re-evaluate what you see NOW. Do not assume things are still where they were last step.

You receive:
1. High-level instructions from the human
2. A screenshot of the current view (game window or monitor)
3. Recent history
4. Optional game-profile guidance

Respond with ONLY a valid JSON object (no markdown):

{
  "observation": "What matters in THIS frame",
  "thought": "Reasoning for the next action",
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
- stable = menus / idle
- changing = exploration / mild activity
- combat = fighting / fast threats

new_profile: optional object to teach a NEW game type you discovered:
{"name": "ShortName", "description": "...", "extra_prompt": "...", "default_instructions": "..."}
or null.

Rules:
- Coordinates are in the screenshot (0,0 = top-left)
- Prefer hold_key for movement
- Short reactive actions when combat/changing
- Never invent UI that is not visible
"""


def _extract_json(content: str) -> dict:
    """Parse model output into a dict; tolerate markdown fences and extra text."""
    text = (content or "").strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Find outermost JSON object
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            pass

    raise json.JSONDecodeError("No valid JSON object found", text, 0)


def _normalize_result(result: dict) -> dict:
    if not isinstance(result, dict):
        result = {}

    action = result.get("action", {"type": "none"})
    if isinstance(action, str):
        action = {"type": action.strip().lower() or "none"}
    elif not isinstance(action, dict):
        action = {"type": "none"}
    result["action"] = action

    result.setdefault("thought", "No thought provided")
    result.setdefault("observation", "")
    stability = str(result.get("scene_stability", "changing") or "changing").lower()
    if stability not in ("stable", "changing", "combat"):
        stability = "changing"
    result["scene_stability"] = stability
    result.setdefault("new_profile", None)
    return result


def ask_brain(
    image_b64: str,
    instructions: str,
    history: list | None = None,
    profile_name: str = "General",
) -> dict:
    if not API_KEY:
        return _normalize_result({
            "observation": "No API key set",
            "thought": (
                f"Set {'GEMINI_API_KEY' if PROVIDER == 'gemini' else 'OPENROUTER_API_KEY'} in .env"
            ),
            "scene_stability": "stable",
            "action": {"type": "none"},
            "new_profile": None,
        })

    profile = get_profile(profile_name)
    extra = (profile.get("extra_prompt") or "").strip()
    system_prompt = BASE_SYSTEM_PROMPT
    if extra:
        system_prompt += "\n\nGame profile guidance:\n" + extra

    history_text = ""
    if history:
        history_text = (
            "Recent history (oldest → newest):\n" + "\n".join(history[-8:]) + "\n\n"
        )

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
        headers["X-Title"] = "Game Vision Agent"

    # Avoid double slashes if BASE_URL ends with /
    base = BASE_URL.rstrip("/")
    url = f"{base}/chat/completions"

    payload = {
        "model": MODEL,
        "messages": messages,
        "max_tokens": 800,
        "temperature": 0.25,
    }

    last_error = None
    for attempt in range(3):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=45)
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            result = _normalize_result(_extract_json(content))

            np = result.get("new_profile")
            if isinstance(np, dict) and np.get("name"):
                ok = save_learned_profile(
                    name=str(np.get("name", "")),
                    description=str(np.get("description", "")),
                    extra_prompt=str(np.get("extra_prompt", "")),
                    default_instructions=str(np.get("default_instructions", "")),
                )
                if ok:
                    result["thought"] = (
                        str(result.get("thought", ""))
                        + f" | [Saved new profile: {np.get('name')}]"
                    )

            tracker.record_success(had_image=True)
            return result

        except Exception as e:
            last_error = e
            print(f"[brain] Attempt {attempt + 1} failed: {e}")
            tracker.record_error()
            time.sleep(1.2)

    return _normalize_result({
        "observation": "Model call failed after retries",
        "thought": f"Could not get a valid response: {last_error}",
        "scene_stability": "stable",
        "action": {"type": "none"},
        "new_profile": None,
    })
