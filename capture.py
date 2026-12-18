import mss
import numpy as np
import cv2
from PIL import Image
import io
import base64
from config import CAPTURE_MONITOR, MAX_IMAGE_SIZE, PREFER_ROBLOX_WINDOW

# Reuse one mss instance for speed
_sct = None
_last_region = None          # stores the last captured region so we can map coordinates

def get_sct():
    global _sct
    if _sct is None:
        _sct = mss.mss()
    return _sct


def find_roblox_window():
    """Try to find the Roblox game window. Returns region dict or None."""
    try:
        import pygetwindow as gw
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
    Returns (BGR image, region_dict).
    """
    global _last_region
    sct = get_sct()
    region = None

    if PREFER_ROBLOX_WINDOW:
        region = find_roblox_window()

    if region is None:
        mon = sct.monitors[CAPTURE_MONITOR]
        region = {
            "left": mon["left"],
            "top": mon["top"],
            "width": mon["width"],
            "height": mon["height"]
        }

    _last_region = region
    shot = sct.grab(region)
    img = np.array(shot)
    img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    return img, region


def get_last_region() -> dict | None:
    """Return the region used for the most recent capture."""
    return _last_region


def resize_for_model(img: np.ndarray) -> tuple[np.ndarray, float]:
    """
    Resize so longest side is MAX_IMAGE_SIZE.
    Returns (resized_image, scale_factor).
    scale_factor is original_size / new_size (used to map model coords back).
    """
    h, w = img.shape[:2]
    scale = min(MAX_IMAGE_SIZE / max(h, w), 1.0)
    if scale < 1.0:
        new_w = int(w * scale)
        new_h = int(h * scale)
        img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
        # scale_factor to convert from model image coords → original capture coords
        inv_scale = 1.0 / scale
    else:
        inv_scale = 1.0
    return img, inv_scale


def image_to_base64(img: np.ndarray) -> str:
    """Convert BGR numpy image to base64 JPEG."""
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(img_rgb)
    buffer = io.BytesIO()
    pil_img.save(buffer, format="JPEG", quality=85)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def map_coords_to_screen(x: int, y: int, inv_scale: float = 1.0) -> tuple[int, int]:
    """
    Convert coordinates from the (possibly resized) model image
    back to absolute screen coordinates.
    """
    region = _last_region or {"left": 0, "top": 0}
    # First undo the resize
    orig_x = int(x * inv_scale)
    orig_y = int(y * inv_scale)
    # Then add the window/monitor offset
    screen_x = region["left"] + orig_x
    screen_y = region["top"] + orig_y
    return screen_x, screen_y
