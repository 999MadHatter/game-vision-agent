"""Optional debug overlay — draws click targets on frames for recordings / preview."""

import cv2
import numpy as np


def draw_click_marker(frame: np.ndarray, x: int, y: int, label: str = "") -> np.ndarray:
    """
    Draw a visible marker at (x, y) in image coordinates (not screen).
    Returns a copy with the overlay drawn.
    """
    out = frame.copy()
    h, w = out.shape[:2]

    # Clamp
    x = int(max(0, min(x, w - 1)))
    y = int(max(0, min(y, h - 1)))

    # Crosshair + circle
    color = (0, 255, 0)
    cv2.circle(out, (x, y), 18, color, 2)
    cv2.circle(out, (x, y), 4, color, -1)
    cv2.line(out, (x - 28, y), (x - 10, y), color, 2)
    cv2.line(out, (x + 10, y), (x + 28, y), color, 2)
    cv2.line(out, (x, y - 28), (x, y - 10), color, 2)
    cv2.line(out, (x, y + 10), (x, y + 28), color, 2)

    if label:
        cv2.putText(
            out,
            label[:40],
            (min(x + 20, w - 120), max(y - 20, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            color,
            1,
            cv2.LINE_AA,
        )

    return out


def draw_status_bar(frame: np.ndarray, text: str) -> np.ndarray:
    """Draw a small status bar at the top of the frame."""
    out = frame.copy()
    h, w = out.shape[:2]
    cv2.rectangle(out, (0, 0), (w, 28), (0, 0, 0), -1)
    cv2.putText(
        out,
        text[:100],
        (8, 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        1,
        cv2.LINE_AA,
    )
    return out
