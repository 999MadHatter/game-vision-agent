# Roblox AI Agent

A hybrid computer-use AI agent for **your own** Roblox games.

- Local screen capture + mouse/keyboard
- Remote open-source Vision-Language Model (default: **Gemma 4 31B**)
- Live Gradio dashboard with thought stream, pause, record, and live instructions

> Only use this on games you own / control.

---

## Features

- **Roblox window targeting** – automatically finds and captures the Roblox window when possible
- **Live thought stream** – see exactly what the AI is observing and planning
- **Editable instructions** – change goals at any time while it runs
- **Pause / Resume / Emergency Stop** (F8 by default)
- **Session recording**
- **Short-term memory** of recent steps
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

Then open the Gradio page that appears, start Roblox, and click **Start Agent**.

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

---

## Tips for best results

1. Keep the Roblox window reasonably large and unobstructed.
2. Start with simple instructions (“Walk forward”, “Open the inventory”, “Go to the nearest island”).
3. Use the thought stream to understand why it is making decisions.
4. If it gets stuck, pause → update instructions → resume.

---

## Project Structure

```
main.py          # Agent loop + emergency stop
capture.py       # Smart screen / Roblox window capture
brain.py         # Vision model + prompt
actions.py       # Mouse & keyboard execution
dashboard.py     # Gradio control panel
recorder.py      # Video recording
config.py        # Settings
```

---

Built for experimentation on your own experiences.
