# Game Vision Agent

**See the screen. Think out loud. Act.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

A hybrid **computer-use agent** for games and apps you’re **allowed** to automate: your own Roblox experiences, offline/single-player titles, prototypes, and test builds.

It captures a window (or the monitor), sends frames to a vision-language model, streams the model’s reasoning live, and can drive mouse and keyboard.

> **Repo name:** `roblox-ai-agent` (started for Roblox; works with many games via window title matching.)

---

## ⚠️ Before you use this

- **You** are responsible for complying with each game’s Terms of Service, Roblox rules, and local law.
- Prefer **your own games**, private servers, and environments that explicitly allow automation.
- **Do not** use this to cheat in online competitive games or to violate anti-cheat policies.
- The authors provide the software **as-is** and are not liable for bans, data loss, or misuse.

This is a research / experimentation tool, not a productized bot service.

---

## Do I need a GPU?

**No local GPU required.**

| Component | Runs on | Needs your GPU? |
|-----------|---------|------------------|
| Capture, Gradio UI, mouse/keyboard | Your PC | No |
| Vision + reasoning model | OpenRouter or Gemini API | No (provider’s servers) |

An 8 GB RAM laptop without a dedicated GPU is enough for the local side. You need Python, an API key, and a network connection.

---

## Features

- **Multi-game capture** — match any window title (`Roblox`, `Minecraft`, your build, …)
- **Live thought stream** — observation, reasoning, and actions in real time
- **Adaptive timing** — faster in combat, slower on stable menus
- **Profiles** — General, Platformer, Tycoon, Adventure, Combat, Menu, Roblox + learned profiles
- **Dry-run mode** — brain only; no mouse/keyboard
- **Debug overlay** on recordings
- **Usage estimates** (calls / rough tokens)
- **F8 emergency stop** + PyAutoGUI corner fail-safe
- **Session JSON logs** and optional video
- **Smoke test** — `python test_setup.py`

---

## Quick start

### 1. Install

```bash
git clone https://github.com/999MadHatter/roblox-ai-agent.git
cd roblox-ai-agent

python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure (never commit secrets)

```bash
copy .env.example .env    # Windows
# cp .env.example .env    # macOS/Linux
```

Edit `.env`:

```env
PROVIDER=openrouter
OPENROUTER_API_KEY=sk-or-v1-...
MODEL=google/gemma-4-31b-it

WINDOW_TITLE_MATCH=Roblox
DRY_RUN=true
ADAPTIVE_MODE=true
```

- OpenRouter: https://openrouter.ai  
- Optional Gemini API: `PROVIDER=gemini` + key from [Google AI Studio](https://aistudio.google.com/apikey)  
  *(Developer API — not the gemini.google.com chat UI.)*

### 3. Smoke test

```bash
python test_setup.py
```

Fix any **FAIL** lines before running the agent. **WARN** is usually fine (game closed, key not set yet).

### 4. Run

```bash
python main.py
```

Open the Gradio page → choose a profile → keep **Dry-run** on first → **Start Agent**.  
Emergency stop: **F8**.

---

## Target any game window

```env
WINDOW_TITLE_MATCH=Roblox
WINDOW_TITLE_MATCH=Minecraft
WINDOW_TITLE_MATCH=Roblox,Minecraft,MyGame
PREFER_GAME_WINDOW=false   # full primary monitor
```

---

## Profiles

| Profile | Use for |
|---------|---------|
| General | Default |
| Platformer | Obbies, jump puzzles |
| Tycoon | Collect / upgrade |
| Adventure | Open world, RPG |
| Combat | Fighting |
| Menu | Shops, settings |
| Roblox | Roblox-specific UI |
| Custom_* | Auto-learned → `custom_profiles.json` (local, not in git) |

---

## Adaptive mode

| `scene_stability` | Default interval |
|-------------------|------------------|
| `combat` | 1.2s (`FAST_INTERVAL`) |
| `changing` | 2.5s (`THINK_INTERVAL`) |
| `stable` | 3.0s (`SLOW_INTERVAL`) |

Disable with `ADAPTIVE_MODE=false`.

---

## Gemma vs Gemini

| | **Gemma** | **Gemini** |
|---|-----------|------------|
| What | Open-weight models | Closed cloud models/API |
| In this repo | Default via OpenRouter | Optional `PROVIDER=gemini` |
| Chat website | — | gemini.google.com is **not** the API |

---

## Project layout

```
main.py           Agent loop
test_setup.py     Health / smoke tests
capture.py        Window/monitor capture + coords
brain.py          VLM client + profile learning
actions.py        Mouse/keyboard
dashboard.py      Gradio UI
profiles.py       Builtin profiles
overlay.py        Debug markers
usage.py          Usage estimates
recorder.py       Video
config.py         Env settings
LICENSE           MIT
SECURITY.md       Secret handling notes
```

---

## Making the repo public (checklist for maintainers)

- [x] `.env` gitignored; only `.env.example` committed  
- [x] `logs/`, `recordings/`, `custom_profiles.json` gitignored  
- [x] MIT `LICENSE`  
- [x] `SECURITY.md`  
- [x] Clear ToS / misuse disclaimer in README  
- [ ] Confirm **no API keys** in git history (`git log -p | findstr /i key` or GitHub secret scanning)  
- [ ] Rotate any key that was ever committed  
- [ ] Optional: rename repo to `game-vision-agent` for clarity  

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Import FAILs in smoke test | Activate venv; `pip install -r requirements.txt` |
| No window found | Open the game; adjust `WINDOW_TITLE_MATCH` |
| API FAIL | Check key, provider, model id, quotas |
| Clicks wrong place | Keep window still; use overlay + dry-run |

---

## License

[MIT](LICENSE) — free to use and modify; **no warranty**.

---

```bash
python test_setup.py && python main.py
```

Built for learning and testing on experiences you’re allowed to automate.
