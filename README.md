<div align="center">

# Game Vision Agent

### See the screen. Think out loud. Act.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Status](https://img.shields.io/badge/status-experimental-orange.svg)](#)

**Hybrid computer-use agent** for games and apps you’re **allowed** to automate.  
Captures a window → asks a vision model what to do → streams its reasoning → optional mouse/keyboard control.

No local GPU required. Works on an ordinary laptop.

[Quick start](#-quick-start) · [What you can / cannot do](#-what-you-can-and-cannot-do) · [Examples](#-example-sessions) · [Smoke test](#-smoke-test) · [Config](#%EF%B8%8F-configuration-reference)

</div>

---

## ⚠️ Read this first

| You should… | You should not… |
|-------------|------------------|
| Use it on **your own** games / experiences | Use it to cheat in online competitive games |
| Use private servers / offline titles that allow tools | Bypass anti-cheat or ToS |
| Start in **dry-run** and watch the thought stream | Blindly trust clicks on accounts you care about |
| Keep **F8** ready as an emergency stop | Commit API keys or share `.env` |

You are responsible for complying with each platform’s rules (including Roblox), the law, and common sense.  
This is a **research / learning tool**, not a productized bot service. Software is provided **as-is**, no warranty.

---

## What is this?

```text
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Your game  │────▶│  Vision model    │────▶│  Mouse/keyboard │
│  (window)   │     │  (remote API)    │     │  (optional)     │
└─────────────┘     └────────┬─────────┘     └─────────────────┘
                             │
                             ▼
                    Live thought stream
                    (Gradio dashboard)
```

1. **Eyes** — screenshot of a target window (or the whole monitor)  
2. **Brain** — open or cloud vision-language model (Gemma via OpenRouter, or Gemini API)  
3. **Hands** — structured actions: click, hold key, type, wait…  
4. **You** — live instructions, pause, dry-run, record, F8 stop  

Repo folder is still named `roblox-ai-agent` (where the project started). The agent is **not** limited to Roblox.

---

## Do I need a GPU?

**No.**

| Part | Where it runs | Your GPU? |
|------|----------------|-----------|
| Capture, Gradio UI, input | Your PC | Not needed |
| Vision + reasoning | OpenRouter / Gemini API | Not needed |

An **8 GB RAM laptop without a dedicated GPU** is enough for the local side. You need Python, a network connection, and an API key.

---

## What you can and cannot do

### You *can*

| Goal | How |
|------|-----|
| Test AI on **your own** Roblox place (obby, tycoon, adventure clone) | `WINDOW_TITLE_MATCH=Roblox` + profile `Roblox` / `Adventure` |
| Drive a **single-player / offline** game that allows automation | Match its window title; pick Platformer / Combat / etc. |
| Navigate menus and click obvious UI | Profile `Menu`; dry-run first |
| Watch the model “think” without touching input | **Dry-run ON** |
| Record a session with click markers | Toggle Recording + debug overlay |
| Speed up in fights, slow down on menus | `ADAPTIVE_MODE=true` (default) |
| Let the model invent a new game profile | It can save to local `custom_profiles.json` |
| Point at Minecraft, a browser game, your Unity build… | Change `WINDOW_TITLE_MATCH` |

### You *cannot* (or should not) expect

| Expectation | Reality |
|-------------|---------|
| Perfect human-level play out of the box | It’s step-by-step vision + one action per cycle — great for testing, not a pro bot |
| Pixel-perfect every time | Window moves, UI scales, and model mistakes happen — use overlay + dry-run |
| Instant reaction like a local aim script | Each step waits on an API call (seconds, not milliseconds) |
| To ignore game ToS / anti-cheat | Online competitive abuse can get accounts banned — don’t |
| To use gemini.google.com chat as the brain | That’s a website. Use OpenRouter or a **Gemini API** key from AI Studio |
| Local offline brain on 8 GB RAM | Default design is **remote** VLM; local big VLMs need more hardware |
| Magic multi-step plans in one reply | Current loop = **one** structured action per think cycle |

---

## Example sessions

### 1) Safe first run (recommended)

```text
Goal:     See what the model notices — no clicks
Setup:    DRY_RUN=true
Profile:  General or Adventure
Window:   Your game open and visible
You do:   Start Agent → read the thought stream → Stop
```

**Good signs:** observations mention real UI on screen; actions look plausible; usage counter increases.

### 2) Your Roblox obby (owned experience)

```text
WINDOW_TITLE_MATCH=Roblox
Profile:  Platformer
Instructions: "Play the obby carefully. Move slowly, jump only when needed."
Dry-run:  first ON, then OFF when you trust it
```

### 3) Tycoon collect loop

```text
Profile:  Tycoon
Instructions: "Collect cash and claim buttons. Buy only cheap obvious upgrades."
```

### 4) Adventure / Blox Fruits-style test place

```text
Profile:  Adventure
Instructions: "Find the nearest NPC or quest marker and interact. Re-check the screen every step."
```

Adaptive mode should flip toward `combat` or `changing` when things get busy.

### 5) Another game entirely

```env
WINDOW_TITLE_MATCH=Minecraft
# or
WINDOW_TITLE_MATCH=MyGame,Unity
# or full screen:
PREFER_GAME_WINDOW=false
```

---

## Features

- **Multi-game window capture** (title substring match, comma-separated)
- **Live thought stream** in Gradio (observation → reasoning → action)
- **Editable instructions** anytime + presets
- **Game profiles**: General, Platformer, Tycoon, Adventure, Combat, Menu, Roblox + learned customs
- **Adaptive timing** from `scene_stability` (`stable` / `changing` / `combat`)
- **Dry-run** — brain only
- **Debug overlay** on recordings (crosshair + status bar)
- **Usage estimates** (calls / rough tokens)
- **F8 emergency stop** + PyAutoGUI corner fail-safe
- **Session JSON logs** + optional AVI recording
- **Smoke test** — `python test_setup.py`

---

## Quick start

### 1. Install

```bash
git clone https://github.com/999MadHatter/roblox-ai-agent.git
cd roblox-ai-agent

python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
# source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure (never commit secrets)

```bash
# Windows
copy .env.example .env

# macOS / Linux
# cp .env.example .env
```

Minimum `.env`:

```env
PROVIDER=openrouter
OPENROUTER_API_KEY=sk-or-v1-your-key-here
MODEL=google/gemma-4-31b-it

WINDOW_TITLE_MATCH=Roblox
DRY_RUN=true
ADAPTIVE_MODE=true
```

| Provider | Where to get a key |
|----------|--------------------|
| **OpenRouter** (default) | [openrouter.ai](https://openrouter.ai) — Gemma and many models |
| **Gemini API** (optional) | [Google AI Studio](https://aistudio.google.com/apikey) — set `PROVIDER=gemini` |

> **Gemma ≠ Gemini.** Gemma is the open-weight line (default here). Gemini is Google’s cloud API/product. The chat site gemini.google.com is **not** an API for this agent.

### 3. Smoke test

```bash
python test_setup.py
```

| Result | Meaning |
|--------|---------|
| **FAIL = 0** | Safe to run the agent |
| **WARN only** | Usually OK (game closed, key not set yet) |
| **Any FAIL** | Fix before `python main.py` |

Checks: Python, dependencies, project imports, `.env`, profiles, capture, safe actions, optional API ping.

### 4. Run

```bash
python main.py
```

1. Gradio opens in the browser  
2. Open your game window  
3. Pick a **profile**  
4. Leave **Dry-run** on the first time  
5. **Start Agent**  
6. Emergency stop: **F8** (or slam the mouse into a screen corner)

---

## Configuration reference

| Variable | Default | Meaning |
|----------|---------|---------|
| `PROVIDER` | `openrouter` | `openrouter` or `gemini` |
| `OPENROUTER_API_KEY` | — | OpenRouter key |
| `MODEL` | `google/gemma-4-31b-it` | OpenRouter model id |
| `GEMINI_API_KEY` | — | AI Studio key if using Gemini |
| `GEMINI_MODEL` | `gemini-2.0-flash` | Gemini model id |
| `WINDOW_TITLE_MATCH` | `Roblox` | Comma-separated title substrings |
| `PREFER_GAME_WINDOW` | `true` | `false` = full primary monitor |
| `THINK_INTERVAL` | `2.5` | Default seconds between steps |
| `FAST_INTERVAL` | `1.2` | Used when `scene_stability=combat` |
| `SLOW_INTERVAL` | `3.0` | Used when `stable` |
| `ADAPTIVE_MODE` | `true` | Auto-switch intervals |
| `DRY_RUN` | `false` | No real mouse/keyboard if `true` |
| `MAX_IMAGE_SIZE` | `1280` | Longest image side sent to the model |
| `EMERGENCY_STOP_KEY` | `f8` | Global stop hotkey |

---

## Profiles

| Profile | Best for |
|---------|----------|
| **General** | Unknown / mixed games |
| **Platformer** | Obbies, jump puzzles |
| **Tycoon** | Collectors, upgrades |
| **Adventure** | Open world, RPG, islands |
| **Combat** | Fighting, dodging |
| **Menu** | Shops, settings UI |
| **Roblox** | Roblox-specific UI habits |
| **Custom_*** | Learned locally → `custom_profiles.json` (gitignored) |

Switch profiles in the dashboard anytime. Instructions update to that profile’s defaults (you can edit them after).

---

## Adaptive mode

Each step the model reports `scene_stability`:

```text
combat    → FAST_INTERVAL   (fights, threats)
changing  → THINK_INTERVAL  (exploration)
stable    → SLOW_INTERVAL   (menus, idle)
```

Turn off with `ADAPTIVE_MODE=false`.

---

## Project layout

```text
main.py           Agent loop, adaptive timing, logging
test_setup.py     Smoke / health checks
capture.py        Window or monitor capture + coordinate mapping
brain.py          Vision API client + JSON parsing + profile learning
actions.py        Mouse / keyboard (hold_key, safety releases)
dashboard.py      Gradio UI
profiles.py       Builtin + custom profiles
overlay.py        Debug markers for recordings
usage.py          Call / token estimates
recorder.py       Session video
config.py         Loads .env
.env.example      Template (safe to commit)
LICENSE           MIT
SECURITY.md       Secrets & reporting
```

Runtime outputs (local only, gitignored):

```text
logs/                 Session JSON
recordings/           AVI captures
custom_profiles.json  Learned profiles
```

---

## Troubleshooting

| Problem | Try this |
|---------|----------|
| Smoke test import FAIL | Activate venv; `pip install -r requirements.txt` |
| No game window found | Open the game; fix `WINDOW_TITLE_MATCH`; or `PREFER_GAME_WINDOW=false` |
| API FAIL | Check key, `PROVIDER`, model id, billing / rate limits |
| Clicks miss | Keep the window still; use debug overlay; verify dry-run off only when ready |
| Model invents UI | Tighten instructions; prefer dry-run until observations look grounded |
| Keys stuck | Stop agent / F8 — `release_all_keys` runs on stop |
| Want slower cost burn | Raise `THINK_INTERVAL`; stay on `stable` scenes; use dry-run |

---

## Security & going public

- **Never commit** `.env` or API keys (`.gitignore` already excludes them).
- Logs and recordings can contain **desktop screenshots** — keep them private.
- If a key ever leaked in git history, **rotate it** at the provider immediately.
- See [SECURITY.md](SECURITY.md).

Maintainer checklist (if you open the repo):

- [x] `.env` gitignored; `.env.example` only  
- [x] `logs/`, `recordings/`, `custom_profiles.json` gitignored  
- [x] MIT license + disclaimer  
- [ ] Confirm no secrets in history  
- [ ] Optional rename to `game-vision-agent`  

---

## License

[MIT](LICENSE) — free to use and modify; **no warranty**.

---

<div align="center">

**Verify → configure → dry-run → then go live.**

```bash
python test_setup.py && python main.py
```

Built for learning and testing on experiences you’re allowed to automate.

</div>
