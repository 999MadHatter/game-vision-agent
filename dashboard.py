import gradio as gr
from datetime import datetime
from config import MODEL, DRY_RUN

# Shared state
state = {
    "running": False,
    "paused": False,
    "recording": False,
    "dry_run": DRY_RUN,
    "instructions": "Explore the game carefully. Describe what you see and wait for more specific instructions.",
    "thoughts": [],
    "last_observation": "",
    "last_action": "",
    "status": "Idle",
    "steps": 0,
}

INSTRUCTION_PRESETS = {
    "Explore": "Explore the game carefully. Describe important UI elements, NPCs, and paths you see.",
    "Walk Forward": "Hold W to walk forward carefully. Avoid falling and stop if you see a hazard or menu.",
    "Open Inventory": "Find and open the inventory or backpack. Click the correct button if you see it.",
    "Talk to NPC": "Find the nearest NPC or quest giver and interact with them (usually E or click).",
    "Obby Safe": "Play the obby carefully. Move slowly, jump only when needed, and avoid falling.",
    "Tycoon Collect": "Collect cash / claim buttons in the tycoon. Click collectors and buy upgrades if cheap and obvious.",
    "Blox-style Farm": "Look for enemies or resources to farm. Attack safely and collect drops when possible.",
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
    state["steps"] += 1


def create_dashboard(start_callback, stop_callback):
    with gr.Blocks(title="Roblox AI Agent", theme=gr.themes.Soft()) as demo:
        gr.Markdown(
            f"# Roblox AI Agent\n"
            f"Model: `{MODEL}`  |  Dry-run: **{'ON (no real inputs)' if state['dry_run'] else 'OFF'}**  |  Emergency stop: **F8**"
        )

        with gr.Row():
            status_box = gr.Textbox(label="Status", value="Idle", interactive=False)
            record_status = gr.Textbox(label="Recording", value="Off", interactive=False)
            steps_box = gr.Textbox(label="Steps", value="0", interactive=False)

        with gr.Row():
            preset = gr.Dropdown(
                label="Instruction Presets",
                choices=list(INSTRUCTION_PRESETS.keys()),
                value=None,
                interactive=True,
            )
            dry_run_toggle = gr.Checkbox(
                label="Dry-run (observe only, no mouse/keyboard)",
                value=state["dry_run"],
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

        thoughts = gr.Textbox(
            label="Live Thought Stream",
            lines=14,
            interactive=False,
        )

        with gr.Row():
            observation = gr.Textbox(label="Last Observation", lines=2, interactive=False)
            last_action = gr.Textbox(label="Last Action", lines=2, interactive=False)

        # --- callbacks ---

        def update_instructions(new_instr):
            state["instructions"] = new_instr
            return new_instr

        def apply_preset(name):
            if name and name in INSTRUCTION_PRESETS:
                state["instructions"] = INSTRUCTION_PRESETS[name]
                return INSTRUCTION_PRESETS[name]
            return state["instructions"]

        def toggle_dry_run(val):
            state["dry_run"] = bool(val)
            return state["dry_run"]

        def on_start():
            state["running"] = True
            state["paused"] = False
            state["status"] = "Running"
            state["steps"] = 0
            start_callback()
            return "Running", "On" if state["recording"] else "Off", "0"

        def on_pause():
            if not state["running"]:
                return state["status"]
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

        def refresh():
            thoughts_text = "\n\n".join(state["thoughts"]) if state["thoughts"] else "No thoughts yet..."
            return (
                state["status"],
                "On" if state["recording"] else "Off",
                str(state["steps"]),
                thoughts_text,
                state["last_observation"],
                state["last_action"],
            )

        instructions.change(update_instructions, inputs=instructions, outputs=instructions)
        preset.change(apply_preset, inputs=preset, outputs=instructions)
        dry_run_toggle.change(toggle_dry_run, inputs=dry_run_toggle, outputs=None)

        start_btn.click(on_start, outputs=[status_box, record_status, steps_box])
        pause_btn.click(on_pause, outputs=status_box)
        stop_btn.click(on_stop, outputs=status_box)
        record_btn.click(on_record, outputs=record_status)

        demo.load(refresh, None, [status_box, record_status, steps_box, thoughts, observation, last_action])
        gr.Timer(1.2).tick(refresh, None, [status_box, record_status, steps_box, thoughts, observation, last_action])

    return demo
