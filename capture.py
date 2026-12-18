import mss
import numpy as np
import cv2
from PIL import Image
import io
import base64
from config import (
    CAPTURE_MONITOR,
    MAX_IMAGE_SIZE,
    PREFER_GAME_WINDOW,
    WINDOW_TITLE_MATCH,
)

_sct = None
_last_region = None


def get_sct():
    global _sct
    if _sct is None:
        _sct = mss.mss()
    return _sct


def _match_tokens() -> list[str]:
    raw = WINDOW_TITLE_MATCH or ""
    return [t.strip().lower() for t in raw.split(",") if t.strip()]


def find_game_window():
    """
    Find a visible window whose title contains any of WINDOW_TITLE_MATCH tokens.
    Returns region dict or None.
    """
    tokens = _match_tokens()
    if not tokens:
        return None

    try:
        import pygetwindow as gw

        candidates = []
        for w in gw.getAllWindows():
            title = (w.title or "").lower()
            if not title or not w.visible:
                continue
            if w.width < 200 or w.height < 200:
                continue
            if any(tok in title for tok in tokens):
                candidates.append(w)

        if not candidates:
            return None

        best = max(candidates, key=lambda w: w.width * w.height)
        return {
            "left": best.left,
            "top": best.top,
            "width": best.width,
            "height": best.height,
            "title": best.title,
        }
    except Exception as e:
        print(f"[capture] Window detection failed: {e}")
        return None


def capture_screen() -> tuple:
    """
    Capture game window (if configured/found) or primary monitor.
    Returns (BGR image, region_dict).
    """
    global _last_region
    sct = get_sct()
    region = None

    if PREFER_GAME_WINDOW:
        region = find_game_window()

    if region is None:
        mon = sct.monitors[CAPTURE_MONITOR]
        region = {
            "left": mon["left"],
            "top": mon["top"],
            "width": mon["width"],
            "height": mon["height"],
            "title": "monitor",
        }

    _last_region = region
    # mss only needs left/top/width/height
    grab_region = {
        "left": region["left"],
        "top": region["top"],
        "width": region["width"],
        "height": region["height"],
    }
    shot = sct.grab(grab_region)
    img = np.array(shot)
    img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    return img, region


def get_last_region():
    return _last_region


def resize_for_model(img: np.ndarray) -> tuple:
    h, w = img.shape[:2]
    scale = min(MAX_IMAGE_SIZE / max(h, w), 1.0)
    if scale < 1.0:
        new_w = int(w * scale)
        new_h = int(h * scale)
        img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
        inv_scale = 1.0 / scale
    else:
        inv_scale = 1.0
    return img, inv_scale


def image_to_base64(img: np.ndarray) -> str:
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(img_rgb)
    buffer = io.BytesIO()
    pil_img.save(buffer, format="JPEG", quality=85)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def map_coords_to_screen(x: int, y: int, inv_scale: float = 1.0) -> tuple:
    region = _last_region or {"left": 0, "top": 0}
    orig_x = int(x * inv_scale)
    orig_y = int(y * inv_scale)
    return region["left"] + orig_x, region["top"] + orig_y
