"""Non-blocking local audio alert manager."""

from threading import Lock
from time import monotonic
import logging
from pathlib import Path

from .detections import Detection

logger = logging.getLogger(__name__)


class AlertManager:
    def __init__(self, cooldown_seconds: float = 8.0, audio_path: Path | None = None):
        self.cooldown_seconds = max(0.0, cooldown_seconds)
        self.audio_path = Path(audio_path) if audio_path else None
        self._last_alarm: dict[str, float] = {}
        self._acknowledged = False
        self._lock = Lock()

    def process(self, detection: Detection) -> bool:
        kind = detection.normalized_class
        with self._lock:
            if self._acknowledged:
                return False
            now = monotonic()
            if now - self._last_alarm.get(kind, 0.0) < self.cooldown_seconds:
                return False
            self._last_alarm[kind] = now
        self._play(kind)
        return True

    def acknowledge(self) -> None:
        with self._lock:
            self._acknowledged = True
        self.stop_sound()

    def reset(self) -> None:
        with self._lock:
            self._acknowledged = False

    @staticmethod
    def stop_sound() -> None:
        try:
            import winsound

            winsound.PlaySound(None, winsound.SND_PURGE)
        except (ImportError, RuntimeError) as exc:
            logger.warning("Unable to stop audio alert: %s", exc)

    def _play(self, kind: str) -> None:
        try:
            import winsound

            if self.audio_path and self.audio_path.is_file():
                winsound.PlaySound(str(self.audio_path), winsound.SND_FILENAME | winsound.SND_ASYNC)
            else:
                alias = "SystemHand" if kind == "fire" else "SystemExclamation"
                winsound.PlaySound(alias, winsound.SND_ALIAS | winsound.SND_ASYNC)
        except (ImportError, RuntimeError) as exc:
            logger.warning("Audio alert unavailable for %s: %s", kind, exc)

