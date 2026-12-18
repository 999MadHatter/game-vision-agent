# Roblox AI Agent

A hybrid computer-use AI agent for **your own** Roblox games.

- Local screen capture + mouse/keyboard
- Remote open-source Vision-Language Model (default: **Gemma 4 31B**)
- Live Gradio dashboard with thought stream, pause, record, and live instructions

> Only use this on games you own / control.

---

## Features

- **Roblox window targeting** – automatically finds and captures the Roblox window
- **Correct coordinate mapping** – clicks land in the right place even when the window is offset or the image is resized
- **Live thought stream** – see exactly what the AI is observing and planning
- **Editable instructions** – change goals at any time while it runs
- **Pause / Resume / Emergency Stop** (F8 by default)
- **Session recording** (video)
- **Session logging** (JSON of every thought + action)
- **Timed key holds** (`hold_key`) for natural movement
- Short-term memory of recent steps
- Retries + robust JSON parsing

---

## Quick Start

```bash
git clone https://github.com/999MadHatter/roblox-ai-agent.git
cd roblox-ai-agent

python -m venv venv
venv\Scripts\activate          # Windows

pip install -r requirements.txt

copy .env.example .env
# → put your OpenRouter API key in .env

python main.py
```

Then open the Gradio page, start Roblox, and click **Start Agent**.

---

## Model

Default: `google/gemma-4-31b-it`  
Free (rate-limited) alternative: `google/gemma-4-31b-it:free`

Change it in `.env`.

---

## Controls

| Action              | How                          |
|---------------------|------------------------------|
| Start               | Dashboard button             |
| Pause / Resume      | Dashboard button             |
| Stop                | Dashboard button             |
| Emergency Stop      | Press **F8**                 |
| Change instructions | Edit the text box anytime    |
| Record session      | Toggle Recording button      |

Logs are saved automatically to the `logs/` folder when the agent stops.

---

## Tips for best results

1. Keep the Roblox window reasonably large and unobstructed.
2. Start with simple instructions (“Walk forward toward the glowing portal”, “Open the inventory”, “Talk to the NPC”).
3. Use the thought stream to understand why it is making decisions.
4. Prefer giving it clear sub-goals rather than huge multi-step plans at once.
5. If it gets stuck, pause → update instructions → resume.

---

## Project Structure

```
main.py          # Agent loop + emergency stop + logging
capture.py       # Smart screen / Roblox window capture + coord mapping
brain.py         # Vision model + prompt
actions.py       # Mouse & keyboard execution (incl. hold_key)
dashboard.py     # Gradio control panel
recorder.py      # Video recording
config.py        # Settings
logs/            # Auto-saved session JSON logs
```

---

Built for experimentation on your own experiences.
