"""Built-in + learned game profiles (any game, not just Roblox)."""

import json
from pathlib import Path

CUSTOM_PATH = Path("custom_profiles.json")

BUILTIN = {
    "General": {
        "description": "Default all-purpose behavior for any game",
        "extra_prompt": "",
        "default_instructions": "Explore carefully. Describe what you see and wait for more specific instructions.",
    },
    "Platformer": {
        "description": "Obbies, Mario-likes, precision jumping",
        "extra_prompt": """
Platformer / obstacle course.
Priorities: stay on platforms, avoid falling/hazards, short careful movements, jump only with a clear landing.
""",
        "default_instructions": "Play carefully. Move slowly, jump only when needed, avoid hazards.",
    },
    "Tycoon": {
        "description": "Tycoons, idle bases, collect/upgrade loops",
        "extra_prompt": """
Tycoon / base builder.
Priorities: collect currency, click claim/collector buttons, buy cheap obvious upgrades.
""",
        "default_instructions": "Collect resources and claim buttons. Buy cheap obvious upgrades when available.",
    },
    "Adventure": {
        "description": "Open world / RPG / islands / quests (e.g. Blox Fruits-style)",
        "extra_prompt": """
Adventure / RPG.
Priorities: quests, NPCs, markers, inventory when needed. Re-check enemy and objective positions every step — the world moves.
""",
        "default_instructions": "Find NPCs, quest markers, and objectives. Progress carefully; re-evaluate each frame.",
    },
    "Combat": {
        "description": "Action combat — attack, dodge, survive",
        "extra_prompt": """
Combat.
Priorities: stay alive, attack when safe, dodge incoming attacks, disengage if low health.
Enemy positions change — never assume they stayed put.
""",
        "default_instructions": "Fight carefully. Attack when safe, dodge when needed, don't die.",
    },
    "Menu": {
        "description": "UI-heavy menus, settings, shops",
        "extra_prompt": """
Menu / UI navigation.
Priorities: read labels, click the correct buttons, avoid accidental confirms, use Esc/Back if lost.
""",
        "default_instructions": "Navigate the menus carefully. Click only clearly relevant options.",
    },
    "Roblox": {
        "description": "Roblox-specific habits (proximity prompts, backpack, etc.)",
        "extra_prompt": """
Roblox client.
Common patterns: proximity prompts (E), backpack/inventory, mobile-style buttons on PC,
respawn/reset, game-specific HUDs. Prefer obvious highlighted prompts.
""",
        "default_instructions": "Play this Roblox experience carefully. Use proximity prompts and clear UI.",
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
    merged = dict(BUILTIN)
    merged.update(_load_custom())
    return merged


def get_profile(name: str) -> dict:
    return all_profiles().get(name, BUILTIN["General"])


def list_profile_names() -> list[str]:
    return list(all_profiles().keys())


def save_learned_profile(name: str, description: str, extra_prompt: str, default_instructions: str) -> bool:
    name = (name or "").strip()
    if not name:
        return False
    if name in BUILTIN:
        name = f"Custom_{name}"

    custom = _load_custom()
    custom[name] = {
        "description": description or f"Learned profile: {name}",
        "extra_prompt": extra_prompt or "",
        "default_instructions": default_instructions
        or f"Play using what you learned about {name}.",
        "learned": True,
    }
    _save_custom(custom)
    print(f"[profiles] Saved learned profile → {name}")
    return True
