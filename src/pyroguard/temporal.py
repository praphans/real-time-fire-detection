"""Temporal persistence filtering for stable alerts."""

from collections import defaultdict
from dataclasses import dataclass

from .detections import Detection


@dataclass(frozen=True, slots=True)
class TemporalUpdate:
    detections: list[Detection]
    newly_active: set[str]
    active_types: set[str]


class TemporalAnalyzer:
    def __init__(self, persistence_frames: int = 2, max_missing_frames: int = 2):
        self.persistence_frames = max(1, persistence_frames)
        self.max_missing_frames = max(1, max_missing_frames)
        self._streaks: dict[str, int] = defaultdict(int)
        self._missing: dict[str, int] = defaultdict(int)
        self._active: set[str] = set()

    def update(self, detections: list[Detection]) -> TemporalUpdate:
        by_type: dict[str, list[Detection]] = defaultdict(list)
        for detection in detections:
            by_type[detection.normalized_class].append(detection)
        newly_active: set[str] = set()
        for kind in set(self._streaks) | set(by_type):
            if kind in by_type:
                self._streaks[kind] += 1
                self._missing[kind] = 0
                if self._streaks[kind] >= self.persistence_frames and kind not in self._active:
                    newly_active.add(kind)
                    self._active.add(kind)
            else:
                self._missing[kind] += 1
                self._streaks[kind] = 0
                if self._missing[kind] >= self.max_missing_frames:
                    self._active.discard(kind)
        stable = [d for d in detections if d.normalized_class in self._active]
        return TemporalUpdate(stable, newly_active, set(self._active))

    def reset(self) -> None:
        self._streaks.clear()
        self._missing.clear()
        self._active.clear()

