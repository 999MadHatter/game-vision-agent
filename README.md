# Roblox AI Agent

A hybrid computer-use AI agent for **your own** Roblox games.

- Local screen capture + mouse/keyboard
- Remote open-source Vision-Language Model (default: **Gemma 4 31B**)
- Live Gradio dashboard with thought stream, profiles, dry-run, and debug overlay

> Only use this on games you own / control.

---

## Features

- **Roblox window targeting** + correct coordinate mapping
- **Game profiles**: General, Obby, Tycoon, Adventure, Combat
- **Live thought stream** + instruction presets
- **Dry-run mode** (observe without moving mouse/keyboard)
- **Debug overlay** on recordings (click crosshairs + status bar)
- **Usage estimates** (API call count + rough token estimate)
- Pause / Resume / **F8 emergency stop**
- Session video recording + JSON logs
- Timed key holds for natural movement

---

## Quick Start

```bash
git clone https://github.com/999MadHatter/roblox-ai-agent.git
cd roblox-ai-agent

python -m venv venv
venv\Scripts\activate          # Windows

pip install -r requirements.txt

copy .env.example .env
# → add your OpenRouter API key

python main.py
```

Open the Gradio page → pick a **Game Profile** → enable **Dry-run** for the first test → Start Agent.

---

## Game Profiles

| Profile    | Best for                                      |
|------------|-----------------------------------------------|
| General    | Default / mixed                               |
| Obby       | Obstacle courses, careful platforming         |
| Tycoon     | Collectors, buy buttons, base building        |
| Adventure  | Islands, NPCs, quests, Blox Fruits-style games |
| Combat     | Fighting, dodging, staying alive              |

Profiles add extra guidance to the model prompt and set sensible default instructions.

---

## Model

Default: `google/gemma-4-31b-it`  
Free (rate-limited): `google/gemma-4-31b-it:free`

Set in `.env`.

---

## Controls

| Action              | How                          |
|---------------------|------------------------------|
| Start / Pause / Stop| Dashboard buttons            |
| Emergency Stop      | **F8**                       |
| Profile             | Dropdown                     |
| Instructions        | Text box or presets         |
| Dry-run             | Checkbox                     |
| Debug overlay       | Checkbox (affects recordings)|
| Record              | Toggle Recording             |

Outputs:
- `logs/` — JSON session logs + usage
- `recordings/` — AVI videos (with optional overlay)

---

## Tips

1. First run with **Dry-run ON**.
2. Pick the profile that matches your game type.
3. Keep the Roblox window large and visible.
4. Give clear sub-goals.
5. Watch the thought stream + usage estimate.

---

## Project Structure

```
main.py          # Agent loop
capture.py       # Window capture + coord mapping
brain.py         # Vision model + prompt
actions.py       # Mouse / keyboard
dashboard.py     # Gradio UI
profiles.py      # Game profiles
overlay.py       # Debug click markers
usage.py         # API usage estimates
recorder.py      # Video recording
config.py        # Settings
```

---

Built for experimentation on your own experiences.
