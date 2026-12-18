import mss
import numpy as np
import cv2
from PIL import Image
import io
import base64
from config import CAPTURE_MONITOR, MAX_IMAGE_SIZE


def capture_screen() -> np.ndarray:
    """Capture the primary monitor and return as BGR numpy array."""
    with mss.mss() as sct:
        monitor = sct.monitors[CAPTURE_MONITOR]
        screenshot = sct.grab(monitor)
        img = np.array(screenshot)
        # Convert BGRA to BGR
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        return img


def resize_for_model(img: np.ndarray) -> np.ndarray:
    """Resize image so the longest side is MAX_IMAGE_SIZE."""
    h, w = img.shape[:2]
    scale = min(MAX_IMAGE_SIZE / max(h, w), 1.0)
    if scale < 1.0:
        new_w = int(w * scale)
        new_h = int(h * scale)
        img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    return img


def image_to_base64(img: np.ndarray) -> str:
    """Convert BGR numpy image to base64 JPEG string."""
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(img_rgb)
    buffer = io.BytesIO()
    pil_img.save(buffer, format="JPEG", quality=85)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")
