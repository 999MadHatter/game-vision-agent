import pyautogui
import time

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.04


def click(x: int, y: int, button: str = "left"):
    pyautogui.click(x, y, button=button)


def move_to(x: int, y: int, duration: float = 0.15):
    pyautogui.moveTo(x, y, duration=duration)


def press_key(key: str):
    pyautogui.press(key)


def key_down(key: str):
    pyautogui.keyDown(key)


def key_up(key: str):
    pyautogui.keyUp(key)


def type_text(text: str, interval: float = 0.03):
    pyautogui.write(text, interval=interval)


def scroll(amount: int):
    pyautogui.scroll(amount)


def perform_action(action: dict):
    """
    Execute a structured action from the brain.
    Supported types: click, move, key, key_down, key_up, type, scroll, wait, none
    """
    if not action:
        return

    action_type = str(action.get("type", "none")).lower().strip()

    try:
        if action_type == "click":
            x = int(action.get("x", 0))
            y = int(action.get("y", 0))
            button = action.get("button", "left")
            click(x, y, button)

        elif action_type == "move":
            x = int(action.get("x", 0))
            y = int(action.get("y", 0))
            duration = float(action.get("duration", 0.15))
            move_to(x, y, duration)

        elif action_type == "key":
            key = str(action.get("key", "")).lower()
            if key:
                press_key(key)

        elif action_type == "key_down":
            key = str(action.get("key", "")).lower()
            if key:
                key_down(key)

        elif action_type == "key_up":
            key = str(action.get("key", "")).lower()
            if key:
                key_up(key)

        elif action_type == "type":
            text = str(action.get("text", ""))
            if text:
                type_text(text)

        elif action_type == "scroll":
            amount = int(action.get("amount", 0))
            scroll(amount)

        elif action_type == "wait":
            seconds = float(action.get("seconds", 0.5))
            time.sleep(max(0.1, min(seconds, 5.0)))

        elif action_type == "none":
            pass

        else:
            print(f"[actions] Unknown action type: {action_type}")

    except Exception as e:
        print(f"[actions] Failed to execute {action_type}: {e}")
