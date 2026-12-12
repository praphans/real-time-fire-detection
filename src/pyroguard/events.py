"""Local JSON detection event history."""

import json
from pathlib import Path
from threading import Lock
from typing import Any

from .detections import Detection


class EventStore:
    """Persist detection events in a small JSON document."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = Lock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._records = self._load()

    def _load(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        try:
            value = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"Unable to read event history: {self.path}") from exc
        if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
            raise ValueError(f"Event history must contain a JSON list: {self.path}")
        return value

    def _save(self) -> None:
        temporary = self.path.with_name(f".{self.path.name}.tmp")
        temporary.write_text(json.dumps(self._records, indent=2), encoding="utf-8")
        temporary.replace(self.path)

    def record(self, detection: Detection) -> int:
        with self._lock:
            event_id = max((int(item.get("id", 0)) for item in self._records), default=0) + 1
            self._records.append(
                {
                    "id": event_id,
                    "timestamp": detection.timestamp.isoformat(),
                    "event_type": detection.normalized_class,
                    "confidence": detection.confidence,
                    "bbox": list(detection.bbox),
                    "acknowledged": False,
                }
            )
            self._save()
            return event_id

    def recent(self, limit: int = 100) -> list[tuple[str, str, float, bool]]:
        with self._lock:
            if limit <= 0:
                return []
            return [
                (
                    str(item["timestamp"]),
                    str(item["event_type"]),
                    float(item["confidence"]),
                    bool(item.get("acknowledged", False)),
                )
                for item in reversed(self._records[-max(0, limit) :])
            ]
