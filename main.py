from __future__ import annotations

import json
import threading
import time
from datetime import datetime
from pathlib import Path

from pynput import keyboard

from actions import perform_action, release_all_keys
from brain import ask_brain
from capture import capture_screen, image_to_base64, map_coords_to_screen, resize_for_model
from config import (
    ADAPTIVE_MODE,
    EMERGENCY_STOP_KEY,
    FAST_INTERVAL,
    MAX_HISTORY,
    MODEL,
    PROVIDER,
    SLOW_INTERVAL,
    THINK_INTERVAL,
    WINDOW_TITLE_MATCH,
)
from dashboard import add_thought, create_dashboard, get_state
from overlay import draw_click_marker, draw_status_bar
from recorder import SessionRecorder
from usage import tracker

agent_thread = None
stop_event = threading.Event()
recorder = SessionRecorder()
history = []
session_log = []
current_inv_scale = 1.0
_loop_lock = threading.Lock()


def on_press(key):
    try:
        name = getattr(key, "name", None)
        if name and str(name).lower() == EMERGENCY_STOP_KEY:
            print("\n[EMERGENCY STOP] Hotkey pressed")
            stop_agent()
    except Exception:
        pass


def interval_for_stability(stability: str) -> float:
    if not ADAPTIVE_MODE:
        return THINK_INTERVAL
    s = (stability or "changing").lower()
    if s == "combat":
        return FAST_INTERVAL
    if s == "stable":
        return SLOW_INTERVAL
    return THINK_INTERVAL


def save_session_log():
    if not session_log:
        return
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = log_dir / f"session_{timestamp}.json"
    payload = {
        "provider": PROVIDER,
        "model": MODEL,
        "window_match": WINDOW_TITLE_MATCH,
        "usage": tracker.as_dict(),
        "started": session_log[0]["time"] if session_log else None,
        "steps": session_log,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"[log] Saved session → {path}")
    print(f"[usage] {tracker.summary()}")


def agent_loop():
    global history, session_log, current_inv_scale
    state = get_state()
    print("[agent] Loop started (adaptive=%s)" % ADAPTIVE_MODE)

    try:
        while not stop_event.is_set() and state.get("running"):
            if state.get("paused"):
                time.sleep(0.25)
                continue

            step_interval = THINK_INTERVAL

            try:
                frame, region = capture_screen()
                small, inv_scale = resize_for_model(frame)
                current_inv_scale = inv_scale
                img_b64 = image_to_base64(small)

                profile_name = state.get("profile", "General")
                instructions = state.get("instructions", "")
                result = ask_brain(
                    img_b64, instructions, history, profile_name=profile_name
                )

                observation = result.get("observation", "")
                thought = result.get("thought", "")
                action = result.get("action", {"type": "none"})
                if not isinstance(action, dict):
                    action = {"type": "none"}
                stability = result.get("scene_stability", "changing")
                action_str = str(action)

                add_thought(
                    f"[{stability}] {thought}\n→ Action: {action_str}",
                    observation=observation,
                    action=action_str,
                )

                history.append(
                    f"[{stability}] Obs: {str(observation)[:70]} | Action: {action.get('type')}"
                )
                history = history[-MAX_HISTORY:]

                session_log.append({
                    "time": datetime.now().isoformat(),
                    "profile": profile_name,
                    "observation": observation,
                    "thought": thought,
                    "scene_stability": stability,
                    "action": action,
                    "region": {
                        k: (region or {}).get(k)
                        for k in ("left", "top", "width", "height", "title")
                    },
                    "dry_run": state.get("dry_run", False),
                })

                record_frame = frame
                if state.get("debug_overlay", True):
                    label = f"{action.get('type', 'none')}"
                    if action.get("type") in ("click", "move"):
                        try:
                            mx = int(float(action.get("x", 0)) * inv_scale)
                            my = int(float(action.get("y", 0)) * inv_scale)
                            record_frame = draw_click_marker(frame, mx, my, label=label)
                        except Exception:
                            pass
                    title = str((region or {}).get("title", ""))[:30]
                    record_frame = draw_status_bar(
                        record_frame,
                        f"{title} | {profile_name} | {stability} | {label}",
                    )

                if state.get("recording"):
                    if not recorder.recording:
                        recorder.start()
                    recorder.add_frame(record_frame)
                else:
                    if recorder.recording:
                        recorder.stop()

                if action.get("type") not in (None, "none", ""):
                    if state.get("dry_run", False):
                        print(f"[dry-run] Would execute: {action}")
                    else:
                        def mapper(x, y):
                            return map_coords_to_screen(x, y, current_inv_scale)

                        perform_action(
                            action,
                            inv_scale=current_inv_scale,
                            map_coords_fn=mapper,
                        )

                step_interval = interval_for_stability(str(stability))

            except Exception as e:
                add_thought(f"Error in agent loop: {e}")
                time.sleep(1.0)

            time.sleep(step_interval)
    finally:
        release_all_keys()
        if recorder.recording:
            recorder.stop()
        save_session_log()
        state["running"] = False
        state["status"] = "Stopped"
        print("[agent] Loop stopped")


def start_agent():
    global agent_thread, stop_event, history, session_log
    with _loop_lock:
        if agent_thread is not None and agent_thread.is_alive():
            print("[agent] Already running")
            return
        stop_event.clear()
        history = []
        session_log = []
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
    print("Game Vision Agent")
    print("=" * 50)
    print(f"Provider:       {PROVIDER}")
    print(f"Model:          {MODEL}")
    print(f"Window match:   {WINDOW_TITLE_MATCH}")
    print(f"Adaptive mode:  {ADAPTIVE_MODE}")
    print(f"Emergency stop: {EMERGENCY_STOP_KEY.upper()}")
    print("Dashboard opening in browser...")
    print()

    listener = keyboard.Listener(on_press=on_press)
    listener.start()

    demo = create_dashboard(start_callback=start_agent, stop_callback=stop_agent)
    demo.launch(server_name="127.0.0.1", server_port=7860, share=False)
