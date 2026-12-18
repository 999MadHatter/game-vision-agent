import pyautogui
import time
from pynput import keyboard

# Safety: fail-safe (move mouse to corner to abort)
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.05


def click(x: int, y: int, button: str = "left"):
    """Click at screen coordinates."""
    pyautogui.click(x, y, button=button)


def move_to(x: int, y: int, duration: float = 0.2):
    pyautogui.moveTo(x, y, duration=duration)


def press_key(key: str):
    """Press a single key (e.g. 'w', 'space', 'esc')."""
    pyautogui.press(key)


def key_down(key: str):
    pyautogui.keyDown(key)


def key_up(key: str):
    pyautogui.keyUp(key)


def type_text(text: str, interval: float = 0.03):
    pyautogui.write(text, interval=interval)


def scroll(amount: int):
    """Positive = up, negative = down."""
    pyautogui.scroll(amount)


def perform_action(action: dict):
    """
    Execute a structured action coming from the brain.
    Expected format examples:
    {"type": "click", "x": 500, "y": 300}
    {"type": "key", "key": "w"}
    {"type": "key_down", "key": "w"}
    {"type": "key_up", "key": "w"}
    {"type": "type", "text": "hello"}
    {"type": "wait", "seconds": 1.0}
    {"type": "scroll", "amount": -3}
    """
    action_type = action.get("type", "").lower()

    if action_type == "click":
        click(int(action["x"]), int(action["y"]), action.get("button", "left"))
    elif action_type == "move":
        move_to(int(action["x"]), int(action["y"]), action.get("duration", 0.2))
    elif action_type == "key":
        press_key(action["key"])
    elif action_type == "key_down":
        key_down(action["key"])
    elif action_type == "key_up":
        key_up(action["key"])
    elif action_type == "type":
        type_text(action["text"])
    elif action_type == "scroll":
        scroll(int(action.get("amount", 0)))
    elif action_type == "wait":
        time.sleep(float(action.get("seconds", 0.5)))
    else:
        print(f"[actions] Unknown action type: {action_type}")
