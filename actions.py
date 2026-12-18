from __future__ import annotations

import pyautogui
import time

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.04

_held_keys: set[str] = set()


def click(x: int, y: int, button: str = "left"):
    pyautogui.click(int(x), int(y), button=button)


def move_to(x: int, y: int, duration: float = 0.15):
    pyautogui.moveTo(int(x), int(y), duration=max(0.0, float(duration)))


def press_key(key: str):
    pyautogui.press(key)


def key_down(key: str):
    key = key.lower().strip()
    if not key:
        return
    pyautogui.keyDown(key)
    _held_keys.add(key)


def key_up(key: str):
    key = key.lower().strip()
    if not key:
        return
    try:
        pyautogui.keyUp(key)
    finally:
        _held_keys.discard(key)


def release_all_keys():
    """Release any keys we are still holding."""
    for key in list(_held_keys):
        try:
            pyautogui.keyUp(key)
        except Exception:
            pass
    _held_keys.clear()


def type_text(text: str, interval: float = 0.03):
    # pyautogui.write only handles characters it can map; ignore failures per char batch
    pyautogui.write(text, interval=interval)


def scroll(amount: int):
    pyautogui.scroll(int(amount))


def hold_key(key: str, seconds: float):
    """Press and hold a key for a duration, then release (safe if interrupted)."""
    key = key.lower().strip()
    if not key:
        return
    pyautogui.keyDown(key)
    _held_keys.add(key)
    try:
        time.sleep(max(0.05, min(float(seconds), 3.0)))
    finally:
        try:
            pyautogui.keyUp(key)
        except Exception:
            pass
        _held_keys.discard(key)


def _coerce_action(action) -> dict | None:
    """Ensure action is a dict; models sometimes return a string."""
    if action is None:
        return None
    if isinstance(action, dict):
        return action
    if isinstance(action, str):
        return {"type": action.strip().lower() or "none"}
    return {"type": "none"}


def perform_action(action: dict, inv_scale: float = 1.0, map_coords_fn=None):
    """
    Execute a structured action from the brain.

    Supported types:
      click, move, key, key_down, key_up, hold_key, type, scroll, wait, none
    """
    action = _coerce_action(action)
    if not action:
        return

    action_type = str(action.get("type", "none")).lower().strip()

    def to_screen(x, y):
        try:
            xi, yi = int(float(x)), int(float(y))
        except (TypeError, ValueError):
            xi, yi = 0, 0
        if map_coords_fn:
            return map_coords_fn(xi, yi)
        return xi, yi

    try:
        if action_type == "click":
            x, y = to_screen(action.get("x", 0), action.get("y", 0))
            button = str(action.get("button", "left") or "left")
            click(x, y, button)

        elif action_type == "move":
            x, y = to_screen(action.get("x", 0), action.get("y", 0))
            duration = float(action.get("duration", 0.15) or 0.15)
            move_to(x, y, duration)

        elif action_type == "key":
            key = str(action.get("key", "") or "").lower().strip()
            if key:
                press_key(key)

        elif action_type == "key_down":
            key = str(action.get("key", "") or "").lower().strip()
            if key:
                key_down(key)

        elif action_type == "key_up":
            key = str(action.get("key", "") or "").lower().strip()
            if key:
                key_up(key)

        elif action_type == "hold_key":
            key = str(action.get("key", "") or "").lower().strip()
            seconds = float(action.get("seconds", 0.5) or 0.5)
            if key:
                hold_key(key, seconds)

        elif action_type == "type":
            text = str(action.get("text", "") or "")
            if text:
                type_text(text)

        elif action_type == "scroll":
            amount = int(float(action.get("amount", 0) or 0))
            scroll(amount)

        elif action_type == "wait":
            seconds = float(action.get("seconds", 0.5) or 0.5)
            time.sleep(max(0.05, min(seconds, 5.0)))

        elif action_type == "none":
            pass

        else:
            print(f"[actions] Unknown action type: {action_type}")

    except Exception as e:
        print(f"[actions] Failed to execute {action_type}: {e}")
