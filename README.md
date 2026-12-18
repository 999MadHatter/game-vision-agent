# Roblox AI Agent

A hybrid computer-use style AI agent designed to play **your own** Roblox games.

It uses:
- Local screen capture + mouse/keyboard control
- A remote open-source Vision-Language Model as the brain
- A live Gradio dashboard so you can see exactly what the AI is thinking

### Features
- Live thought stream
- Pause / Resume
- Session recording
- Persistent high-level instructions you can change at any time
- Safety controls

> This is intended **only** for games you own / control, as per Roblox rules.

---

## Current Default Model
**Google Gemma 4 31B** (`google/gemma-4-31b-it`)  
Excellent vision + reasoning performance.  
There is also a free tier version: `google/gemma-4-31b-it:free` (rate limited).

---

## Hardware Note
This project is designed for laptops **without a strong GPU**.  
The heavy vision + reasoning runs remotely so it stays usable on 8 GB RAM machines.

---

## Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/999MadHatter/roblox-ai-agent.git
cd roblox-ai-agent
```

### 2. Create a virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up your API key
Copy the example env file:
```bash
copy .env.example .env          # Windows
# or
cp .env.example .env            # macOS / Linux
```

Edit `.env` and add your OpenRouter API key (get one free at https://openrouter.ai).

You can also switch to the free model by setting:
```
MODEL=google/gemma-4-31b-it:free
```

### 5. Run
```bash
python main.py
```

The Gradio dashboard will open in your browser.  
Make sure Roblox is open and visible on your screen before starting the agent.

---

## Recommended Models on OpenRouter
- `google/gemma-4-31b-it` (default – strong)
- `google/gemma-4-31b-it:free` (free but rate limited)
- Other good vision models also work

---

## Project Structure
```
├── main.py           # Entry point + agent loop
├── capture.py        # Screen capture
├── actions.py        # Mouse & keyboard control
├── brain.py          # Vision-Language Model interface
├── dashboard.py      # Gradio control panel
├── recorder.py       # Session recording
├── config.py         # Settings
└── .env.example
```

---

## Safety
- Always keep the pause button / emergency stop hotkey ready
- Start with simple instructions
- Test in a private server of your own game first

---

Built for experimentation on your own experiences.
