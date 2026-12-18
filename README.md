# Game Vision Agent

**See the screen. Think out loud. Act.**

A hybrid computer-use agent for games you’re allowed to automate — your own Roblox experiences, offline/single-player titles, prototypes, and test builds. It captures a game window (or the whole monitor), sends frames to a vision-language model, streams the model’s reasoning live, and optionally moves the mouse and keyboard.

> **Repo folder:** `roblox-ai-agent` (started for Roblox; now multi-game.)

---

## Do I need a GPU?

**No.**

| Piece | Where it runs | GPU? |
|--------|----------------|------|
| Screen capture, Gradio UI, mouse/keyboard | Your laptop | **No** |
| Vision + reasoning model | Remote API (OpenRouter or Gemini API) | On **their** servers |

An 8 GB RAM laptop **without** a dedicated GPU is enough for the local side. You only need:

1. Python 3.10+ (3.9 may work)
2. An API key (OpenRouter and/or Google AI Studio)
3. A visible game window

---

## Features

- **Multi-game** — target any window title (`Roblox`, `Minecraft`, your Unity build, …)
- **Live thought stream** — observation, reasoning, action every step
- **Adaptive timing** — faster in combat, slower on stable menus
- **Game profiles** — General, Platformer, Tycoon, Adventure, Combat, Menu, Roblox + **learned** profiles
- **Dry-run** — watch the brain without moving mouse/keyboard
- **Debug overlay** on recordings (click crosshairs)
- **Usage estimates** (API calls / rough tokens)
- **F8 emergency stop**
- **Session JSON logs** + optional video
- **Smoke test** — `python test_setup.py` verifies the install before you play

---

## Quick start

### 1. Clone & install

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

### 2. Configure

```bash
copy .env.example .env   # Windows
# cp .env.example .env   # macOS / Linux
```

Edit `.env`:

```env
PROVIDER=openrouter
OPENROUTER_API_KEY=sk-or-...
MODEL=google/gemma-4-31b-it

# What window to grab (substring match, comma-separated OK)
WINDOW_TITLE_MATCH=Roblox

# First runs: observe only
DRY_RUN=true
ADAPTIVE_MODE=true
```

**OpenRouter:** https://openrouter.ai — easy access to Gemma and other open models.  
**Optional Gemini API:** set `PROVIDER=gemini` and `GEMINI_API_KEY` from [Google AI Studio](https://aistudio.google.com/apikey).  
*(That is the developer API — not the gemini.google.com chat website.)*

### 3. Verify everything works

```bash
python test_setup.py
```

You want **FAIL = 0**. Warnings are OK (e.g. game not open yet, API key still empty).

| Check | What it proves |
|--------|----------------|
| Dependencies | `pip install` worked |
| Project modules | Code imports cleanly |
| Config | `.env` loaded |
| Profiles | Builtin (+ custom) profiles load |
| Capture | Screenshot path works; window match optional |
| Actions | Safe no-op path works |
| API (optional) | Key + model respond |
| GPU note | Confirms remote-model design |

### 4. Run the agent

```bash
python main.py
```

Browser opens → Gradio dashboard → pick a **profile** → keep **Dry-run** on for the first session → **Start Agent**.

Press **F8** anytime for an emergency stop.

---

## Targeting different games

```env
WINDOW_TITLE_MATCH=Roblox
WINDOW_TITLE_MATCH=Minecraft
WINDOW_TITLE_MATCH=Roblox,Minecraft,MyGame
PREFER_GAME_WINDOW=false   # use full primary monitor instead
```

Only automate games/environments where you’re allowed to (your own games, private servers, offline titles that permit tools). **Respect ToS and anti-cheat.**

---

## Profiles

| Profile | Best for |
|---------|----------|
| **General** | Default / unknown games |
| **Platformer** | Obbies, jump puzzles |
| **Tycoon** | Collectors, upgrades |
| **Adventure** | Open world, RPG, islands |
| **Combat** | Fighting, dodging |
| **Menu** | Shops, settings UI |
| **Roblox** | Roblox-specific UI habits |
| **Custom_*** | Saved by the brain into `custom_profiles.json` |

The model can propose a **new profile** when it learns a new game type; that file is reused next run.

---

## Adaptive mode

Each step the model reports `scene_stability`:

| Value | Interval | Meaning |
|--------|----------|---------|
| `combat` | `FAST_INTERVAL` (default 1.2s) | Fights, fast threats |
| `changing` | `THINK_INTERVAL` (2.5s) | Exploration |
| `stable` | `SLOW_INTERVAL` (3.0s) | Menus / idle |

Turn off with `ADAPTIVE_MODE=false`.

---

## Gemma vs Gemini (quick)

| | Gemma | Gemini |
|---|--------|--------|
| Type | Open-weight family | Closed cloud product |
| Default in this repo | Yes (`google/gemma-4-31b-it` via OpenRouter) | Optional API provider |
| gemini.google.com chat | No | That’s a website, not this agent’s API |

Same research lab; different products.

---

## Project layout

```
main.py           Agent loop, adaptive timing, logging
test_setup.py     Smoke test / health check
capture.py        Window or monitor capture + coordinate mapping
brain.py          Vision model calls + profile learning
actions.py        Mouse / keyboard (incl. hold_key)
dashboard.py      Gradio control panel
profiles.py       Builtin + custom_profiles.json
overlay.py        Debug markers on recordings
usage.py          API usage estimates
recorder.py       Session video
config.py         Settings from .env
logs/             JSON session logs
recordings/       AVI captures
```

---

## Safety checklist

1. Run `python test_setup.py` after install or big pulls  
2. First real session: **Dry-run ON**  
3. Keep **F8** in mind  
4. Prefer private / owned games  
5. Don’t use on online competitive titles that ban automation  

PyAutoGUI fail-safe: slam the mouse into a screen corner to abort.

---

## Troubleshooting

| Problem | What to try |
|---------|-------------|
| `test_setup` FAIL on imports | `pip install -r requirements.txt` inside the venv |
| No game window found | Open the game; fix `WINDOW_TITLE_MATCH`; or `PREFER_GAME_WINDOW=false` |
| API FAIL | Check key, `PROVIDER`, model id, billing/limits |
| Clicks miss | Window moved mid-run; keep game window steady; overlay helps debug |
| Slow / expensive | Raise `THINK_INTERVAL`; use dry-run; prefer stable scenes |

---

## License / intent

Built for **experimentation and testing** on experiences you control or are allowed to automate. You are responsible for how you use it.

---

**Verify → configure → dry-run → then go live.**

```bash
python test_setup.py && python main.py
```
