import time
import threading
from pynput import keyboard

from capture import capture_screen, resize_for_model, image_to_base64
from brain import ask_brain
from actions import perform_action
from dashboard import create_dashboard, get_state, add_thought
from recorder import SessionRecorder
from config import THINK_INTERVAL, MAX_HISTORY, EMERGENCY_STOP_KEY

agent_thread = None
stop_event = threading.Event()
recorder = SessionRecorder()
history = []          # short-term memory of recent steps


def on_press(key):
    """Global emergency stop."""
    try:
        if hasattr(key, "name") and key.name == EMERGENCY_STOP_KEY:
            print("\n[EMERGENCY STOP] Hotkey pressed")
            stop_agent()
    except Exception:
        pass


def agent_loop():
    """Main perception → thinking → action loop."""
    global history
    state = get_state()
    print("[agent] Loop started")

    while not stop_event.is_set() and state["running"]:
        if state["paused"]:
            time.sleep(0.25)
            continue

        try:
            # 1. Capture
            frame, region = capture_screen()
            small = resize_for_model(frame)
            img_b64 = image_to_base64(small)

            # 2. Recording
            if state["recording"]:
                if not recorder.recording:
                    recorder.start()
                recorder.add_frame(frame)
            else:
                if recorder.recording:
                    recorder.stop()

            # 3. Ask brain
            instructions = state["instructions"]
            result = ask_brain(img_b64, instructions, history)

            observation = result.get("observation", "")
            thought = result.get("thought", "")
            action = result.get("action", {"type": "none"})

            # Log to dashboard
            add_thought(f"{thought}\n→ Action: {action}", observation)

            # Update short history
            step_summary = f"Obs: {observation[:80]} | Thought: {thought[:100]} | Action: {action.get('type')}"
            history.append(step_summary)
            history = history[-MAX_HISTORY:]

            # 4. Execute
            if action.get("type") not in (None, "none"):
                # Important: if we captured a window, coordinates are relative to that window.
                # For now we assume the model is given the cropped image and we click in screen space.
                # (Window offset is already handled by the region we captured.)
                perform_action(action)

        except Exception as e:
            add_thought(f"Error in agent loop: {e}")
            time.sleep(1.0)

        time.sleep(THINK_INTERVAL)

    if recorder.recording:
        recorder.stop()
    print("[agent] Loop stopped")


def start_agent():
    global agent_thread, stop_event, history
    stop_event.clear()
    history = []
    if agent_thread is None or not agent_thread.is_alive():
        agent_thread = threading.Thread(target=agent_loop, daemon=True)
        agent_thread.start()


def stop_agent():
    stop_event.set()
    state = get_state()
    state["running"] = False
    state["paused"] = False
    state["status"] = "Stopped"


if __name__ == "__main__":
    print("=" * 50)
    print("Roblox AI Agent")
    print("=" * 50)
    print(f"Emergency stop key: {EMERGENCY_STOP_KEY.upper()}")
    print("Make sure Roblox is open and visible.")
    print("Dashboard will open in your browser...")
    print()

    # Start emergency stop listener
    listener = keyboard.Listener(on_press=on_press)
    listener.start()

    demo = create_dashboard(start_callback=start_agent, stop_callback=stop_agent)
    demo.launch(server_name="127.0.0.1", server_port=7860, share=False)
