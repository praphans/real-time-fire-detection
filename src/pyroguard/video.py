"""OpenCV video/camera source and non-destructive video inspection."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np


class VideoError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class VideoInfo:
    source: str
    width: int
    height: int
    fps: float
    frame_count: int
    duration_seconds: float
    codec: str


class OpenCVSource:
    def __init__(self, source: str | int):
        self.source = source
        self.capture: Any = None

    def open(self) -> VideoInfo:
        try:
            import cv2
        except ImportError as exc:
            raise VideoError("opencv-python is not installed") from exc
        self.capture = cv2.VideoCapture(self.source)
        if not self.capture.isOpened():
            raise VideoError(f"Unable to open source: {self.source}")
        fps = float(self.capture.get(cv2.CAP_PROP_FPS) or 0.0)
        count = int(self.capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        codec_value = int(self.capture.get(cv2.CAP_PROP_FOURCC) or 0)
        codec = "".join(chr((codec_value >> (8 * i)) & 0xFF) for i in range(4)).strip("\x00")
        return VideoInfo(
            str(self.source),
            width,
            height,
            fps,
            count,
            count / fps if fps > 0 else 0.0,
            codec or "unknown",
        )

    def read(self) -> tuple[bool, np.ndarray | None]:
        if self.capture is None:
            raise VideoError("Source is not open")
        ok, frame = self.capture.read()
        return bool(ok), frame if ok else None

    def seek_frame(self, frame_number: int) -> bool:
        if self.capture is None:
            return False
        import cv2

        return bool(self.capture.set(cv2.CAP_PROP_POS_FRAMES, max(0, frame_number)))

    def release(self) -> None:
        if self.capture is not None:
            self.capture.release()
            self.capture = None


def inspect_video(path: str | Path, sample_count: int = 12) -> tuple[VideoInfo, list[dict]]:
    """Read representative frames without writing any frames to disk."""
    source = OpenCVSource(str(path))
    info = source.open()
    samples: list[dict] = []
    try:
        positions = (
            [int(info.frame_count * i / max(1, sample_count - 1)) for i in range(sample_count)]
            if info.frame_count
            else [0]
        )
        for position in positions:
            if info.frame_count:
                position = min(position, info.frame_count - 1)
            requested = position
            source.seek_frame(position)
            ok, frame = source.read()
            fallback = None
            while not ok and position > 0 and requested - position < 10:
                position -= 1
                fallback = position
                source.seek_frame(position)
                ok, frame = source.read()
            samples.append(
                {
                    "requested_frame": requested,
                    "decoded_frame": position if ok else None,
                    "fallback_from": requested if fallback is not None else None,
                    "shape": tuple(frame.shape) if ok and frame is not None else None,
                }
            )
    finally:
        source.release()
    return info, samples
