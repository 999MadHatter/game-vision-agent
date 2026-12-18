"""Built-in + learned game profiles. The brain can propose new ones at runtime."""

import json
from pathlib import Path

CUSTOM_PATH = Path("custom_profiles.json")

BUILTIN = {
    "General": {
        "description": "Default all-purpose behavior",
        "extra_prompt": "",
        "default_instructions": "Explore the game carefully. Describe what you see and wait for more specific instructions.",
    },
    "Obby": {
        "description": "Obstacle courses — careful movement and jumping",
        "extra_prompt": """
You are playing an obby (obstacle course).
Priorities: stay on platforms, avoid falling, move deliberately, jump only with a clear landing.
""",
        "default_instructions": "Play the obby carefully. Move slowly, jump only when needed, and avoid falling.",
    },
    "Tycoon": {
        "description": "Tycoons — collect cash, buy buttons, expand",
        "extra_prompt": """
You are playing a tycoon.
Priorities: collect cash/claim buttons, buy cheap obvious upgrades, avoid random wandering.
""",
        "default_instructions": "Collect cash and claim buttons. Buy cheap obvious upgrades when available.",
    },
    "Adventure": {
        "description": "Blox Fruits-style / RPG — islands, NPCs, combat, fruits",
        "extra_prompt": """
You are playing an adventure / RPG style Roblox game (islands, powers, NPCs, quests).
Priorities: read quests and proximity prompts, interact with NPCs, navigate to markers/islands,
fight only when asked or clearly safe, adapt when enemies or objectives move.
""",
        "default_instructions": "Look for NPCs, quest markers, and interactable objects. Progress the current objective carefully.",
    },
    "Combat": {
        "description": "Fighting focused — attack, dodge, stay alive",
        "extra_prompt": """
Combat situation. Priorities: stay alive, attack when safe, dodge incoming attacks,
disengage if health is low. Re-evaluate enemy positions every step — they move.
""",
        "default_instructions": "Fight carefully. Attack when safe, dodge when needed, and don't die.",
    },
}


def _load_custom() -> dict:
    if not CUSTOM_PATH.exists():
        return {}
    try:
        with open(CUSTOM_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception as e:
        print(f"[profiles] Failed to load custom profiles: {e}")
        return {}


def _save_custom(custom: dict):
    try:
        with open(CUSTOM_PATH, "w", encoding="utf-8") as f:
            json.dump(custom, f, indent=2)
    except Exception as e:
        print(f"[profiles] Failed to save custom profiles: {e}")


def all_profiles() -> dict:
    """Builtin + custom merged (custom can override names)."""
    merged = dict(BUILTIN)
    merged.update(_load_custom())
    return merged


def get_profile(name: str) -> dict:
    return all_profiles().get(name, BUILTIN["General"])


def list_profile_names() -> list[str]:
    return list(all_profiles().keys())


def save_learned_profile(name: str, description: str, extra_prompt: str, default_instructions: str) -> bool:
    """
    Persist a new profile created by the brain or user.
    Returns True on success.
    """
    name = (name or "").strip()
    if not name or name in BUILTIN:
        # Don't overwrite builtins; require a distinct name
        if name in BUILTIN:
            name = f"Custom_{name}"
        if not name:
            return False

    custom = _load_custom()
    custom[name] = {
        "description": description or f"Learned profile: {name}",
        "extra_prompt": extra_prompt or "",
        "default_instructions": default_instructions
        or f"Play this game using what you learned about {name}.",
        "learned": True,
    }
    _save_custom(custom)
    print(f"[profiles] Saved learned profile → {name}")
    return True
