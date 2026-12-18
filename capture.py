from __future__ import annotations

import base64
import io

import cv2
import mss
import numpy as np
from PIL import Image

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


def _match_tokens() -> list:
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
            if not title:
                continue
            try:
                if hasattr(w, "isMinimized") and w.isMinimized:
                    continue
            except Exception:
                pass
            try:
                visible = bool(getattr(w, "visible", True))
            except Exception:
                visible = True
            if not visible:
                continue

            width = int(getattr(w, "width", 0) or 0)
            height = int(getattr(w, "height", 0) or 0)
            if width < 200 or height < 200:
                continue
            if any(tok in title for tok in tokens):
                candidates.append(w)

        if not candidates:
            return None

        best = max(candidates, key=lambda w: int(w.width or 0) * int(w.height or 0))
        left = int(best.left)
        top = int(best.top)
        width = int(best.width)
        height = int(best.height)

        # Clamp absurd values; mss supports negative origins on multi-monitor
        if width <= 0 or height <= 0:
            return None

        return {
            "left": left,
            "top": top,
            "width": width,
            "height": height,
            "title": best.title or "",
        }
    except Exception as e:
        print(f"[capture] Window detection failed: {e}")
        return None


def capture_screen():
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
        # monitors[0] is the virtual "all"; [1] is primary
        idx = CAPTURE_MONITOR
        if idx < 0 or idx >= len(sct.monitors):
            idx = 1 if len(sct.monitors) > 1 else 0
        mon = sct.monitors[idx]
        region = {
            "left": int(mon["left"]),
            "top": int(mon["top"]),
            "width": int(mon["width"]),
            "height": int(mon["height"]),
            "title": "monitor",
        }

    _last_region = region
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


def resize_for_model(img: np.ndarray):
    h, w = img.shape[:2]
    if h <= 0 or w <= 0:
        return img, 1.0
    scale = min(MAX_IMAGE_SIZE / max(h, w), 1.0)
    if scale < 1.0:
        new_w = max(1, int(w * scale))
        new_h = max(1, int(h * scale))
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


def map_coords_to_screen(x: int, y: int, inv_scale: float = 1.0):
    region = _last_region or {"left": 0, "top": 0}
    orig_x = int(float(x) * float(inv_scale))
    orig_y = int(float(y) * float(inv_scale))
    return int(region["left"]) + orig_x, int(region["top"]) + orig_y
