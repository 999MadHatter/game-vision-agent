# Game Vision Agent

(Repo: `roblox-ai-agent` — started for Roblox, now a **general** screen+VLM game agent.)

Vision-based computer-use agent for **games you are allowed to automate** (your own games, offline/single-player where permitted, test environments, etc.).

Not limited to Roblox. Point it at any window title match: Roblox, Minecraft, a browser game, your own Unity build, etc.

---

## Important

- Respect each game’s Terms of Service and anti-cheat rules.
- Best used on **your own** experiences, private servers, or explicitly allowed tools.
- Online competitive games often prohibit automation — don’t use this there.

---

## What it does

- Captures a **target window** (or full monitor)
- Sends frames to a vision model (Gemma via OpenRouter, or Gemini API)
- Streams thoughts live in Gradio
- Clicks / types / holds keys
- **Adaptive speed** from `scene_stability` (stable / changing / combat)
- **Learns new profiles** into `custom_profiles.json`
- Dry-run, debug overlay, usage estimates, F8 stop

---

## Quick Start

```bash
git clone https://github.com/999MadHatter/roblox-ai-agent.git
cd roblox-ai-agent
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# add API key; set WINDOW_TITLE_MATCH to your game window title fragment
python main.py
```

### Target any game window

```env
WINDOW_TITLE_MATCH=Roblox
# or
WINDOW_TITLE_MATCH=Minecraft
# or several:
WINDOW_TITLE_MATCH=Roblox,Minecraft,MyGame
# or full screen:
PREFER_GAME_WINDOW=false
```

---

## Profiles

| Profile     | Good for                          |
|-------------|-----------------------------------|
| General     | Anything                          |
| Platformer  | Obbies, jump puzzles              |
| Tycoon      | Collect / upgrade loops           |
| Adventure   | Open world, RPG, islands          |
| Combat      | Fighting                          |
| Menu        | Shops, settings UI                |
| Roblox      | Roblox-specific UI habits         |
| *(learned)* | Auto-saved by the brain           |

---

## Gemma vs Gemini

- **Gemma** = open models (default via OpenRouter)
- **Gemini** = Google’s cloud API (optional `PROVIDER=gemini` + AI Studio key)
- gemini.google.com chat ≠ API

---

## Why multi-game?

ML systems should be tested across categories. Same loop works for platformers, tycoons, RPGs, and menus — only the window target + profile change.

---

Built for experimentation on experiences you’re allowed to automate.
