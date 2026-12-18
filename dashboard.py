from __future__ import annotations

from datetime import datetime

import gradio as gr

from config import DRY_RUN, MODEL, PROVIDER, WINDOW_TITLE_MATCH
from profiles import get_profile, list_profile_names
from usage import tracker

state = {
    "running": False,
    "paused": False,
    "recording": False,
    "dry_run": DRY_RUN,
    "debug_overlay": True,
    "profile": "General",
    "instructions": get_profile("General")["default_instructions"],
    "thoughts": [],
    "last_observation": "",
    "last_action": "",
    "status": "Idle",
    "steps": 0,
}

INSTRUCTION_PRESETS = {
    "Explore": "Explore carefully. Describe important UI, characters, and paths.",
    "Walk Forward": "Hold W to move forward carefully. Stop for hazards or menus.",
    "Open Inventory": "Find and open the inventory/backpack if visible.",
    "Talk / Interact": "Find the nearest NPC or interact prompt and use it (often E or click).",
    "Platformer Safe": "Move slowly, jump only when needed, avoid falling.",
    "Collect / Claim": "Collect resources and click claim/collector buttons.",
    "Combat Careful": "Fight carefully. Attack when safe, dodge when needed.",
}


def get_state():
    return state


def add_thought(thought: str, observation: str = "", action: str = ""):
    timestamp = datetime.now().strftime("%H:%M:%S")
    entry = f"[{timestamp}] {thought}"
    state["thoughts"].insert(0, entry)
    state["thoughts"] = state["thoughts"][:60]
    if observation:
        state["last_observation"] = observation
    if action:
        state["last_action"] = action
    state["steps"] = int(state.get("steps", 0)) + 1


def create_dashboard(start_callback, stop_callback):
    with gr.Blocks(title="Game Vision Agent", theme=gr.themes.Soft()) as demo:
        gr.Markdown(
            f"# Game Vision Agent\n"
            f"Provider: `{PROVIDER}` · Model: `{MODEL}` · "
            f"Window match: `{WINDOW_TITLE_MATCH}` · Emergency: **F8**"
        )

        with gr.Row():
            status_box = gr.Textbox(label="Status", value="Idle", interactive=False)
            record_status = gr.Textbox(label="Recording", value="Off", interactive=False)
            steps_box = gr.Textbox(label="Steps", value="0", interactive=False)
            usage_box = gr.Textbox(
                label="Usage (estimate)", value=tracker.summary(), interactive=False
            )

        with gr.Row():
            profile_dd = gr.Dropdown(
                label="Game Profile",
                choices=list_profile_names(),
                value="General",
                interactive=True,
            )
            preset = gr.Dropdown(
                label="Instruction Presets",
                choices=list(INSTRUCTION_PRESETS.keys()),
                value=None,
                interactive=True,
            )

        with gr.Row():
            dry_run_toggle = gr.Checkbox(
                label="Dry-run (observe only)",
                value=state["dry_run"],
            )
            overlay_toggle = gr.Checkbox(
                label="Debug overlay on recordings",
                value=state["debug_overlay"],
            )

        instructions = gr.Textbox(
            label="Current Instructions (edit anytime)",
            value=state["instructions"],
            lines=3,
            interactive=True,
        )

        with gr.Row():
            start_btn = gr.Button("Start Agent", variant="primary")
            pause_btn = gr.Button("Pause / Resume")
            stop_btn = gr.Button("Stop", variant="stop")
            record_btn = gr.Button("Toggle Recording")
            clear_btn = gr.Button("Clear Thoughts")

        thoughts = gr.Textbox(label="Live Thought Stream", lines=13, interactive=False)

        with gr.Row():
            observation = gr.Textbox(label="Last Observation", lines=2, interactive=False)
            last_action = gr.Textbox(label="Last Action", lines=2, interactive=False)

        def update_instructions(new_instr):
            state["instructions"] = new_instr or ""
            return state["instructions"]

        def apply_preset(name):
            if name and name in INSTRUCTION_PRESETS:
                state["instructions"] = INSTRUCTION_PRESETS[name]
                return INSTRUCTION_PRESETS[name]
            return state["instructions"]

        def apply_profile(name):
            profile = get_profile(name or "General")
            state["profile"] = name or "General"
            state["instructions"] = profile["default_instructions"]
            return profile["default_instructions"]

        def toggle_dry_run(val):
            state["dry_run"] = bool(val)

        def toggle_overlay(val):
            state["debug_overlay"] = bool(val)

        def on_start():
            if state.get("running"):
                return (
                    state.get("status", "Running"),
                    "On" if state["recording"] else "Off",
                    str(state.get("steps", 0)),
                    tracker.summary(),
                )
            state["running"] = True
            state["paused"] = False
            state["status"] = "Running"
            state["steps"] = 0
            state["thoughts"] = []
            state["last_observation"] = ""
            state["last_action"] = ""
            start_callback()
            return "Running", "On" if state["recording"] else "Off", "0", tracker.summary()

        def on_pause():
            if not state.get("running"):
                return state.get("status", "Idle")
            state["paused"] = not state["paused"]
            state["status"] = "Paused" if state["paused"] else "Running"
            return state["status"]

        def on_stop():
            state["running"] = False
            state["paused"] = False
            state["status"] = "Stopped"
            stop_callback()
            return "Stopped"

        def on_record():
            state["recording"] = not state["recording"]
            return "On" if state["recording"] else "Off"

        def on_clear():
            state["thoughts"] = []
            state["last_observation"] = ""
            state["last_action"] = ""
            return "", "", ""

        def refresh():
            thoughts_text = (
                "\n\n".join(state["thoughts"]) if state["thoughts"] else "No thoughts yet..."
            )
            return (
                state.get("status", "Idle"),
                "On" if state.get("recording") else "Off",
                str(state.get("steps", 0)),
                tracker.summary(),
                thoughts_text,
                state.get("last_observation", ""),
                state.get("last_action", ""),
            )

        instructions.change(update_instructions, inputs=instructions, outputs=instructions)
        preset.change(apply_preset, inputs=preset, outputs=instructions)
        profile_dd.change(apply_profile, inputs=profile_dd, outputs=instructions)
        dry_run_toggle.change(toggle_dry_run, inputs=dry_run_toggle, outputs=None)
        overlay_toggle.change(toggle_overlay, inputs=overlay_toggle, outputs=None)

        start_btn.click(
            on_start, outputs=[status_box, record_status, steps_box, usage_box]
        )
        pause_btn.click(on_pause, outputs=status_box)
        stop_btn.click(on_stop, outputs=status_box)
        record_btn.click(on_record, outputs=record_status)
        clear_btn.click(on_clear, outputs=[thoughts, observation, last_action])

        outputs = [
            status_box,
            record_status,
            steps_box,
            usage_box,
            thoughts,
            observation,
            last_action,
        ]
        demo.load(refresh, None, outputs)
        gr.Timer(1.2).tick(refresh, None, outputs)

    return demo
