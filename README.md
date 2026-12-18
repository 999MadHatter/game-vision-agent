<div align="center">

# Game Vision Agent

### See the screen. Think out loud. Act.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Status](https://img.shields.io/badge/status-experimental-orange.svg)](#)

**Hybrid computer-use agent** for games and apps you’re **allowed** to automate.  
Captures a window → asks a vision model what to do → streams its reasoning → optional mouse/keyboard control.

No local GPU required. Works on an ordinary laptop.

[Quick start](#-quick-start) · [What you can / cannot do](#-what-you-can-and-cannot-do) · [Examples](#-example-sessions) · [Related work](#-related-work) · [Smoke test](#-smoke-test)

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

Same family of idea as **computer-use / vision game agents**: see pixels, decide, act.  
Built for **interactive desktop experiments** (your games, test builds), not as a Kaggle submission harness.

---

## Related work

Honest positioning — similar goals, different constraints:

| Project | What it is | How we differ |
|---------|------------|----------------|
| **[Kaggle Generalist Gaming Agent (GGA)](https://generalistgaming.org/)** | Competition: one offline agent plays many **hidden** real-time browser games on a fixed GPU notebook (no internet at eval) | We are **online + desktop**: remote VLM API, any window, human-in-the-loop dashboard. Not a GGA submission kit. |
| **GGA research harnesses** (e.g. fast VLM actor + background coach) | Optimized for competition latency, offline weights, standardized `step()` API | We optimize for **debuggability**: live thoughts, dry-run, profiles, recording |
| **[GamingAgent](https://github.com/lmgame-org/GamingAgent)** (computer-use track) | Research CUAs for specific games + eval harnesses | Same “screenshot → model → input” idea; we stay small, multi-game by window title, Gradio-first |
| **General agents** (OpenChainsaw-style terminal agents, etc.) | Shell/tools/browser automation, not game-loop focused | We are **game-window + VLM action JSON** specialized, not a full personal agent OS |

**Bottom line:** same *research direction* as GGA / computer-use game agents (pixels in, controls out). Different *product shape*: laptop-friendly, API-backed, human-supervised macro for games you control.

---

## Do I need a GPU?

**No.**

| Part | Where it runs | Your GPU? |
|------|----------------|-----------|
| Capture, Gradio UI, input | Your PC | Not needed |
| Vision + reasoning | OpenRouter / Gemini API | Not needed |

An **8 GB RAM laptop without a dedicated GPU** is enough for the local side.

---

## What you can and cannot do

### You *can*

| Goal | How |
|------|-----|
| Test AI on **your own** Roblox place | `WINDOW_TITLE_MATCH=Roblox` + profile |
| Drive allowed offline / single-player games | Match window title; pick a profile |
| Navigate menus and obvious UI | Profile `Menu`; dry-run first |
| Watch reasoning with zero inputs | **Dry-run ON** |
| Record sessions with click markers | Recording + debug overlay |
| Adapt speed in combat vs menus | `ADAPTIVE_MODE=true` |
| Learn a new game profile | Model may save `custom_profiles.json` |

### You *cannot* (or should not) expect

| Expectation | Reality |
|-------------|---------|
| Kaggle GGA leaderboard agent | Different stack (needs offline, competition harness) |
| Pro-level real-time aim / frame-perfect play | ~1–3s per think step over API |
| Pixel-perfect every click | Use overlay + dry-run; windows move |
| gemini.google.com chat as the brain | Use OpenRouter or **Gemini API** (AI Studio) |
| Big local VLM on 8 GB RAM | Default is **remote** model |
| Ignoring ToS / anti-cheat | Don’t — bans are real |

---

## Example sessions

### Safe first run

```text
DRY_RUN=true
Profile: General
→ Start Agent → read thoughts → Stop
```

### Owned Roblox obby

```text
WINDOW_TITLE_MATCH=Roblox
Profile: Platformer
Instructions: Play carefully; jump only when needed.
```

### Tycoon / adventure test places

```text
Profile: Tycoon or Adventure
Re-check the screen every step — entities move.
```

### Another game

```env
WINDOW_TITLE_MATCH=Minecraft
# or full monitor:
PREFER_GAME_WINDOW=false
```

---

## Features

- Multi-game window capture  
- Live thought stream (Gradio)  
- Profiles + learned customs  
- Adaptive timing (`stable` / `changing` / `combat`)  
- Dry-run, debug overlay, usage estimates  
- F8 emergency stop + session logs/recordings  
- `python test_setup.py` smoke test  

---

## Quick start

```bash
git clone https://github.com/999MadHatter/game-vision-agent.git
cd game-vision-agent

python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # then add your API key

python test_setup.py
python main.py
```

`.env` minimum:

```env
PROVIDER=openrouter
OPENROUTER_API_KEY=sk-or-v1-...
MODEL=google/gemma-4-31b-it
WINDOW_TITLE_MATCH=Roblox
DRY_RUN=true
```

Optional Gemini API: `PROVIDER=gemini` + `GEMINI_API_KEY` from [AI Studio](https://aistudio.google.com/apikey).

**Gemma ≠ Gemini** — open weights vs cloud API; chat website ≠ API.

---

## Configuration reference

| Variable | Default | Meaning |
|----------|---------|---------|
| `PROVIDER` | `openrouter` | `openrouter` or `gemini` |
| `OPENROUTER_API_KEY` / `MODEL` | Gemma 4 31B | OpenRouter |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | — | Optional Gemini API |
| `WINDOW_TITLE_MATCH` | `Roblox` | Title substrings (comma-separated) |
| `PREFER_GAME_WINDOW` | `true` | `false` = primary monitor |
| `THINK_INTERVAL` / `FAST_INTERVAL` / `SLOW_INTERVAL` | 2.5 / 1.2 / 3.0 | Adaptive pacing |
| `ADAPTIVE_MODE` | `true` | Use scene_stability |
| `DRY_RUN` | `false` | No real inputs if true |
| `EMERGENCY_STOP_KEY` | `f8` | Global stop |

---

## Project layout

```text
main.py  test_setup.py  capture.py  brain.py  actions.py
dashboard.py  profiles.py  overlay.py  usage.py  recorder.py  config.py
```

Gitignored runtime: `logs/`, `recordings/`, `custom_profiles.json`, `.env`

---

## Troubleshooting

| Problem | Try |
|---------|-----|
| Import FAIL | Activate venv; reinstall requirements |
| No window | Open game; fix `WINDOW_TITLE_MATCH` |
| API FAIL | Key, provider, model, quotas |
| Bad clicks | Steady window; overlay; dry-run first |
| Stuck keys | F8 / Stop (releases keys) |

---

## License

[MIT](LICENSE) — no warranty. See [SECURITY.md](SECURITY.md) for secrets handling.

---

<div align="center">

```bash
python test_setup.py && python main.py
```

**Verify → dry-run → then go live.**

</div>
