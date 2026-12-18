import time
import threading
from capture import capture_screen, resize_for_model, image_to_base64
from brain import ask_brain
from actions import perform_action
from dashboard import create_dashboard, get_state, add_thought
from recorder import SessionRecorder
from config import THINK_INTERVAL

# Global control
agent_thread = None
stop_event = threading.Event()
recorder = SessionRecorder()


def agent_loop():
    """Main perception → thinking → action loop."""
    state = get_state()
    print("[agent] Loop started")

    while not stop_event.is_set() and state["running"]:
        if state["paused"]:
            time.sleep(0.3)
            continue

        try:
            # 1. Capture
            frame = capture_screen()
            small = resize_for_model(frame)
            img_b64 = image_to_base64(small)

            # 2. Record frame if enabled
            if state["recording"]:
                if not recorder.recording:
                    recorder.start()
                recorder.add_frame(frame)
            else:
                if recorder.recording:
                    recorder.stop()

            # 3. Ask the brain
            instructions = state["instructions"]
            result = ask_brain(img_b64, instructions)

            thought = result.get("thought", "No thought returned")
            observation = result.get("observation", "")
            action = result.get("action", {"type": "none"})

            add_thought(thought, observation)

            # 4. Execute action
            if action.get("type") != "none":
                perform_action(action)

        except Exception as e:
            add_thought(f"Error in agent loop: {e}")
            time.sleep(1)

        time.sleep(THINK_INTERVAL)

    if recorder.recording:
        recorder.stop()
    print("[agent] Loop stopped")


def start_agent():
    global agent_thread, stop_event
    stop_event.clear()
    if agent_thread is None or not agent_thread.is_alive():
        agent_thread = threading.Thread(target=agent_loop, daemon=True)
        agent_thread.start()


def stop_agent():
    stop_event.set()
    state = get_state()
    state["running"] = False


if __name__ == "__main__":
    print("Starting Roblox AI Agent...")
    print("Make sure Roblox is open and visible.")
    print("Open the Gradio dashboard that appears in your browser.")

    demo = create_dashboard(start_callback=start_agent, stop_callback=stop_agent)
    demo.launch(server_name="127.0.0.1", server_port=7860, share=False)
