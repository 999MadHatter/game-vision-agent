"""Simple game profiles that tweak the system prompt and default instructions."""

PROFILES = {
    "General": {
        "description": "Default all-purpose behavior",
        "extra_prompt": "",
        "default_instructions": "Explore the game carefully. Describe what you see and wait for more specific instructions.",
    },
    "Obby": {
        "description": "Obstacle courses — careful movement and jumping",
        "extra_prompt": """
You are playing an obby (obstacle course).
Priorities:
- Stay on platforms; avoid falling at all costs.
- Move slowly and deliberately.
- Jump only when necessary and when you have a clear landing.
- Prefer short hold_key movements over long runs.
- If you fall or reset, calmly find the next checkpoint/start.
""",
        "default_instructions": "Play the obby carefully. Move slowly, jump only when needed, and avoid falling.",
    },
    "Tycoon": {
        "description": "Tycoons — collect cash, buy buttons, expand",
        "extra_prompt": """
You are playing a tycoon.
Priorities:
- Collect cash / claim buttons when visible.
- Buy the cheapest useful upgrades when you can afford them.
- Prefer obvious glowing/highlighted buttons.
- Avoid random wandering when collectors are available.
""",
        "default_instructions": "Collect cash and claim buttons. Buy cheap obvious upgrades when available.",
    },
    "Adventure": {
        "description": "Blox Fruits-style / RPG — islands, NPCs, combat, fruits",
        "extra_prompt": """
You are playing an adventure / RPG style Roblox game (islands, powers, NPCs, quests).
Priorities:
- Read on-screen quests, proximity prompts, and NPC dialogue.
- Interact with NPCs using E or click when prompted.
- Fight only when the user asks or when it is clearly safe/required.
- Navigate toward named islands, markers, or quest objectives when visible.
- Open inventories/menus only when needed for the current goal.
""",
        "default_instructions": "Look for NPCs, quest markers, and interactable objects. Progress the current objective carefully.",
    },
    "Combat": {
        "description": "Fighting focused — attack, dodge, stay alive",
        "extra_prompt": """
You are in a combat-focused situation.
Priorities:
- Keep the character alive.
- Attack when enemies are in range and it looks safe.
- Dodge / move sideways if attacks are incoming.
- Use abilities only if their buttons/hotkeys are clearly visible.
- Disengage if health is low or the situation is unclear.
""",
        "default_instructions": "Fight carefully. Attack when safe, dodge when needed, and don't die.",
    },
}


def get_profile(name: str) -> dict:
    return PROFILES.get(name, PROFILES["General"])


def list_profile_names() -> list[str]:
    return list(PROFILES.keys())
