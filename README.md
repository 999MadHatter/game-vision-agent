# Roblox AI Agent

Hybrid computer-use agent for **your own** Roblox games.

> Gemma ≠ Gemini. **Gemma** is Google’s open-weight model family (what we default to via OpenRouter). **Gemini** is Google’s closed cloud product (gemini.google.com + Gemini API). Same research lab, different products. You can optionally point this agent at the **Gemini API** (AI Studio key) — that is not the same as chatting on gemini.google.com.

---

## Highlights

- **Real-time adaptability** — model reports `scene_stability` (`stable` / `changing` / `combat`); agent speeds up or slows down automatically
- **Dynamic profiles** — brain can propose new game profiles; they save to `custom_profiles.json` and show up next run
- **Providers**: OpenRouter (default, Gemma 4 31B) or Google Gemini API
- Roblox window capture + correct click mapping
- Dry-run, debug overlay, usage estimates, F8 emergency stop

---

## Quick Start

```bash
git clone https://github.com/999MadHatter/roblox-ai-agent.git
cd roblox-ai-agent
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# add OPENROUTER_API_KEY (or GEMINI_API_KEY + PROVIDER=gemini)
python main.py
```

First test: enable **Dry-run**, pick profile **Adventure** or **Obby**, Start Agent.

---

## Adaptive mode

When `ADAPTIVE_MODE=true` (default):

| scene_stability | Interval        | Use case                |
|-----------------|-----------------|-------------------------|
| combat          | FAST_INTERVAL   | fights, dodging         |
| changing        | THINK_INTERVAL  | exploration, movement   |
| stable          | SLOW_INTERVAL   | menus, standing still   |

The model must re-read the **current** frame every step — enemies and objectives move.

---

## Learned profiles

If the game doesn’t fit General / Obby / Tycoon / Adventure / Combat, the model may return a `new_profile` object. That profile is saved to `custom_profiles.json` and merged into the dropdown on later runs.

---

## Gemini API (optional)

```env
PROVIDER=gemini
GEMINI_API_KEY=your_ai_studio_key
GEMINI_MODEL=gemini-2.0-flash
```

Key from [Google AI Studio](https://aistudio.google.com/apikey).  
This uses the OpenAI-compatible Gemini endpoint — **not** the gemini.google.com chat UI.

---

## Layout

```
main.py        adaptive loop
brain.py       vision model + profile learning
profiles.py    builtin + custom_profiles.json
capture.py     window capture + coords
actions.py     mouse/keyboard
dashboard.py   Gradio UI
overlay.py     debug markers
usage.py       call/token estimates
```

---

Built for experimentation on your own experiences.
