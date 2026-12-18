import gradio as gr
import threading
import time
from datetime import datetime

# Shared state (simple version)
state = {
    "running": False,
    "paused": False,
    "recording": False,
    "instructions": "Explore the game carefully. Tell me what you see and wait for more specific instructions.",
    "thoughts": [],
    "last_observation": "",
    "status": "Idle"
}


def get_state():
    return state


def add_thought(thought: str, observation: str = ""):
    timestamp = datetime.now().strftime("%H:%M:%S")
    entry = f"[{timestamp}] {thought}"
    state["thoughts"].insert(0, entry)
    state["thoughts"] = state["thoughts"][:50]  # keep last 50
    if observation:
        state["last_observation"] = observation


def create_dashboard(start_callback, stop_callback):
    with gr.Blocks(title="Roblox AI Agent", theme=gr.themes.Soft()) as demo:
        gr.Markdown("# Roblox AI Agent Control Panel")

        with gr.Row():
            status_box = gr.Textbox(label="Status", value="Idle", interactive=False)
            record_status = gr.Textbox(label="Recording", value="Off", interactive=False)

        instructions = gr.Textbox(
            label="Current Instructions (edit anytime)",
            value=state["instructions"],
            lines=3,
            interactive=True
        )

        with gr.Row():
            start_btn = gr.Button("Start Agent", variant="primary")
            pause_btn = gr.Button("Pause / Resume")
            stop_btn = gr.Button("Stop", variant="stop")
            record_btn = gr.Button("Toggle Recording")

        thoughts = gr.Textbox(
            label="Live Thought Stream",
            lines=15,
            interactive=False,
            autoscroll=False
        )

        observation = gr.Textbox(
            label="Last Observation",
            lines=2,
            interactive=False
        )

        def update_instructions(new_instr):
            state["instructions"] = new_instr
            return new_instr

        def on_start():
            state["running"] = True
            state["paused"] = False
            state["status"] = "Running"
            start_callback()
            return "Running", "Off" if not state["recording"] else "On"

        def on_pause():
            state["paused"] = not state["paused"]
            status = "Paused" if state["paused"] else "Running"
            state["status"] = status
            return status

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
                thoughts_text,
                state["last_observation"]
            )

        instructions.change(update_instructions, inputs=instructions, outputs=instructions)
        start_btn.click(on_start, outputs=[status_box, record_status])
        pause_btn.click(on_pause, outputs=status_box)
        stop_btn.click(on_stop, outputs=status_box)
        record_btn.click(on_record, outputs=record_status)

        # Auto-refresh every 1.5 seconds
        demo.load(refresh, None, [status_box, record_status, thoughts, observation])
        gr.Timer(1.5).tick(refresh, None, [status_box, record_status, thoughts, observation])

    return demo
