import os
import cv2
import time
from datetime import datetime
from pathlib import Path

class SessionRecorder:
    def __init__(self, output_dir="recordings"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.recording = False
        self.frames = []
        self.start_time = None
        self.writer = None

    def start(self):
        self.recording = True
        self.frames = []
        self.start_time = time.time()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_path = self.output_dir / f"session_{timestamp}.avi"
        print(f"[recorder] Started recording → {self.current_path}")

    def stop(self):
        self.recording = False
        if self.writer:
            self.writer.release()
            self.writer = None
        print("[recorder] Recording stopped")

    def add_frame(self, frame):
        """frame should be a BGR numpy array"""
        if not self.recording:
            return

        if self.writer is None:
            h, w = frame.shape[:2]
            fourcc = cv2.VideoWriter_fourcc(*"XVID")
            self.writer = cv2.VideoWriter(str(self.current_path), fourcc, 5.0, (w, h))

        self.writer.write(frame)
