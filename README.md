# Roblox AI Agent

A hybrid computer-use AI agent for **your own** Roblox games.

- Local screen capture + mouse/keyboard
- Remote open-source Vision-Language Model (default: **Gemma 4 31B**)
- Live Gradio dashboard with thought stream, pause, record, and live instructions

> Only use this on games you own / control.

---

## Features

- **Roblox window targeting** – finds and captures the Roblox window automatically
- **Correct coordinate mapping** – clicks land correctly even with window offset / image resize
- **Live thought stream** – see observations, reasoning, and actions in real time
- **Editable instructions** + quick presets (Explore, Obby, Tycoon, etc.)
- **Dry-run mode** – watch the AI think without it touching mouse/keyboard
- **Pause / Resume / Emergency Stop** (F8)
- **Session video recording**
- **Session JSON logs** (every thought + action)
- **Timed key holds** for natural movement
- Short-term memory of recent steps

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

Open the Gradio page → start Roblox → click **Start Agent**.

**Recommended first run:** enable **Dry-run** so you can watch the thought stream safely.

---

## Model

Default: `google/gemma-4-31b-it`  
Free (rate-limited): `google/gemma-4-31b-it:free`

Set in `.env`.

---

## Controls

| Action              | How                          |
|---------------------|------------------------------|
| Start               | Dashboard button             |
| Pause / Resume      | Dashboard button             |
| Stop                | Dashboard button             |
| Emergency Stop      | **F8**                       |
| Change instructions | Edit text box or use preset  |
| Dry-run             | Checkbox in dashboard        |
| Record session      | Toggle Recording             |

Logs → `logs/` folder  
Videos → `recordings/` folder

---

## Tips

1. First test with **Dry-run ON**.
2. Keep the Roblox window large and visible.
3. Give clear sub-goals instead of huge multi-step plans.
4. Use the thought stream to debug mistakes.
5. If stuck: Pause → change instructions → Resume.

---

## Project Structure

```
main.py          # Agent loop, emergency stop, logging
capture.py       # Window capture + coordinate mapping
brain.py         # Vision model interface + prompt
actions.py       # Mouse / keyboard execution
dashboard.py     # Gradio UI + presets + dry-run
recorder.py      # Video recording
config.py        # Settings from .env
logs/            # Session JSON logs
recordings/      # Session videos
```

---

Built for experimentation on your own experiences.
