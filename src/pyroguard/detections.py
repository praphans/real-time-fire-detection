"""Detection domain objects shared by the model, engine, and UI."""

from dataclasses import dataclass
from datetime import datetime, timezone


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True, slots=True)
class Detection:
    class_name: str
    confidence: float
    bbox: tuple[int, int, int, int]
    timestamp: datetime

    @property
    def normalized_class(self) -> str:
        value = self.class_name.strip().lower().replace("_", " ")
        if value in {"fire", "flame", "flames", "burning"}:
            return "fire"
        if value in {"smoke", "smokes"}:
            return "smoke"
        return value

