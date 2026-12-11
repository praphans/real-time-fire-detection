"""Runtime configuration for PyroGuard."""

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class DetectionConfig:
    model_path: Path | None = None
    confidence_threshold: float = 0.35
    inference_size: int = 640
    inference_fps: float = 8.0
    persistence_frames: int = 2
    alert_cooldown_seconds: float = 8.0
    audio_path: Path | None = None
    device: str = "auto"
    event_db_path: Path = field(default_factory=lambda: Path("events.sqlite3"))

    def __post_init__(self) -> None:
        self.confidence_threshold = min(1.0, max(0.0, self.confidence_threshold))
        self.inference_fps = max(0.1, self.inference_fps)
        self.persistence_frames = max(1, self.persistence_frames)
        self.inference_size = max(160, self.inference_size)

