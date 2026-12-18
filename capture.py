import mss
import numpy as np
import cv2
from PIL import Image
import io
import base64
from config import CAPTURE_MONITOR, MAX_IMAGE_SIZE, PREFER_ROBLOX_WINDOW

# Reuse one mss instance for speed
_sct = None

def get_sct():
    global _sct
    if _sct is None:
        _sct = mss.mss()
    return _sct


def find_roblox_window():
    """Try to find the Roblox game window. Returns (left, top, width, height) or None."""
    try:
        import pygetwindow as gw
        # Common titles / partial matches
        candidates = []
        for w in gw.getAllWindows():
            title = (w.title or "").lower()
            if "roblox" in title and w.visible and w.width > 200 and w.height > 200:
                candidates.append(w)

        if not candidates:
            return None

        # Prefer the largest visible one
        best = max(candidates, key=lambda w: w.width * w.height)
        return {
            "left": best.left,
            "top": best.top,
            "width": best.width,
            "height": best.height
        }
    except Exception as e:
        print(f"[capture] Window detection failed: {e}")
        return None


def capture_screen() -> tuple[np.ndarray, dict]:
    """
    Capture either the Roblox window or the primary monitor.
    Returns (BGR image, region_dict used).
    """
    sct = get_sct()
    region = None

    if PREFER_ROBLOX_WINDOW:
        region = find_roblox_window()

    if region is None:
        # Fallback to primary monitor
        mon = sct.monitors[CAPTURE_MONITOR]
        region = {
            "left": mon["left"],
            "top": mon["top"],
            "width": mon["width"],
            "height": mon["height"]
        }

    shot = sct.grab(region)
    img = np.array(shot)
    img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    return img, region


def resize_for_model(img: np.ndarray) -> np.ndarray:
    """Resize so longest side is MAX_IMAGE_SIZE."""
    h, w = img.shape[:2]
    scale = min(MAX_IMAGE_SIZE / max(h, w), 1.0)
    if scale < 1.0:
        new_w = int(w * scale)
        new_h = int(h * scale)
        img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    return img


def image_to_base64(img: np.ndarray) -> str:
    """Convert BGR numpy image to base64 JPEG."""
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(img_rgb)
    buffer = io.BytesIO()
    pil_img.save(buffer, format="JPEG", quality=85)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")
