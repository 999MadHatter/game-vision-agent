import time
import threading
import json
from datetime import datetime
from pathlib import Path
from pynput import keyboard

from capture import capture_screen, resize_for_model, image_to_base64, map_coords_to_screen
from brain import ask_brain
from actions import perform_action, release_all_keys
from dashboard import create_dashboard, get_state, add_thought
from recorder import SessionRecorder
from config import THINK_INTERVAL, MAX_HISTORY, EMERGENCY_STOP_KEY

agent_thread = None
stop_event = threading.Event()
recorder = SessionRecorder()
history = []
session_log = []
current_inv_scale = 1.0


def on_press(key):
    """Global emergency stop."""
    try:
        if hasattr(key, "name") and key.name == EMERGENCY_STOP_KEY:
            print("\n[EMERGENCY STOP] Hotkey pressed")
            stop_agent()
    except Exception:
        pass


def save_session_log():
    """Write the current session thoughts/actions to a JSON file."""
    if not session_log:
        return
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = log_dir / f"session_{timestamp}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(session_log, f, indent=2)
    print(f"[log] Saved session → {path}")


def agent_loop():
    """Main perception → thinking → action loop."""
    global history, session_log, current_inv_scale
    state = get_state()
    print("[agent] Loop started")

    while not stop_event.is_set() and state["running"]:
        if state["paused"]:
            time.sleep(0.25)
            continue

        try:
            # 1. Capture
            frame, region = capture_screen()
            small, inv_scale = resize_for_model(frame)
            current_inv_scale = inv_scale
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

            # Full session log
            session_log.append({
                "time": datetime.now().isoformat(),
                "observation": observation,
                "thought": thought,
                "action": action,
                "region": region
            })

            # 4. Execute with correct coordinate mapping
            if action.get("type") not in (None, "none"):
                def mapper(x, y):
                    return map_coords_to_screen(x, y, current_inv_scale)

                perform_action(action, inv_scale=current_inv_scale, map_coords_fn=mapper)

        except Exception as e:
            add_thought(f"Error in agent loop: {e}")
            time.sleep(1.0)

        time.sleep(THINK_INTERVAL)

    # Cleanup
    release_all_keys()
    if recorder.recording:
        recorder.stop()
    save_session_log()
    print("[agent] Loop stopped")


def start_agent():
    global agent_thread, stop_event, history, session_log
    stop_event.clear()
    history = []
    session_log = []
    if agent_thread is None or not agent_thread.is_alive():
        agent_thread = threading.Thread(target=agent_loop, daemon=True)
        agent_thread.start()


def stop_agent():
    stop_event.set()
    state = get_state()
    state["running"] = False
    state["paused"] = False
    state["status"] = "Stopped"
    release_all_keys()


if __name__ == "__main__":
    print("=" * 50)
    print("Roblox AI Agent")
    print("=" * 50)
    print(f"Emergency stop key: {EMERGENCY_STOP_KEY.upper()}")
    print("Make sure Roblox is open and visible.")
    print("Dashboard will open in your browser...")
    print()

    listener = keyboard.Listener(on_press=on_press)
    listener.start()

    demo = create_dashboard(start_callback=start_agent, stop_callback=stop_agent)
    demo.launch(server_name="127.0.0.1", server_port=7860, share=False)
