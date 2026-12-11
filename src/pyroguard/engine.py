"""Background video/inference worker."""

from dataclasses import dataclass
from threading import Event, Thread, current_thread
from time import monotonic, perf_counter
from typing import Callable

import numpy as np

from .config import DetectionConfig
from .detections import Detection
from .model import UltralyticsFireSmokeDetector
from .temporal import TemporalAnalyzer
from .video import OpenCVSource, VideoError, VideoInfo


@dataclass(frozen=True, slots=True)
class FrameResult:
    frame: np.ndarray
    detections: list[Detection]
    video_info: VideoInfo
    processing_fps: float
    inference_latency_ms: float


class DetectionEngine:
    def __init__(self, config: DetectionConfig,
                 on_frame: Callable[[FrameResult], None],
                 on_event: Callable[[Detection], None],
                 on_state: Callable[[str], None],
                 on_error: Callable[[str], None]):
        self.config = config
        self.on_frame, self.on_event = on_frame, on_event
        self.on_state, self.on_error = on_state, on_error
        self._stop = Event()
        self._pause = Event()
        self._thread: Thread | None = None
        self._source: OpenCVSource | None = None

    def start(self, source: str | int) -> None:
        if self._thread and self._thread.is_alive():
            raise RuntimeError("Detection is already running")
        self._stop.clear()
        self._pause.clear()
        self._thread = Thread(target=self._bootstrap, args=(source,), daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._source is not None:
            self._source.release()
        if self._thread and self._thread is not current_thread():
            self._thread.join(timeout=3)
        self._thread = None

    def pause(self) -> None:
        self._pause.set()
        self.on_state("Paused")

    def resume(self) -> None:
        self._pause.clear()
        self.on_state("Monitoring")

    def _bootstrap(self, source_value: str | int) -> None:
        try:
            self.on_state("Loading model")
            detector = UltralyticsFireSmokeDetector(self.config)
            self._run(source_value, detector)
        except RuntimeError as exc:
            self.on_error(str(exc))
            self.on_state("Error")

    def _run(self, source_value: str | int, detector: UltralyticsFireSmokeDetector) -> None:
        source = OpenCVSource(source_value)
        self._source = source
        analyzer = TemporalAnalyzer(self.config.persistence_frames)
        try:
            info = source.open()
            self.on_state("Monitoring")
            last_inference = 0.0
            last_detections: list[Detection] = []
            started = perf_counter()
            frame_count = 0
            next_frame_at = monotonic()
            frame_period = 1.0 / info.fps if info.fps > 0 else 0.0
            while not self._stop.is_set():
                if self._pause.is_set():
                    self._stop.wait(0.05)
                    continue
                ok, frame = source.read()
                if not ok or frame is None:
                    break
                now = monotonic()
                latency = 0.0
                if now - last_inference >= 1.0 / self.config.inference_fps:
                    inference_started = perf_counter()
                    last_detections = detector.predict(frame)
                    latency = (perf_counter() - inference_started) * 1000
                    last_inference = now
                    temporal = analyzer.update(last_detections)
                    last_detections = temporal.detections
                    for kind in temporal.newly_active:
                        candidates = [d for d in last_detections if d.normalized_class == kind]
                        if candidates:
                            self.on_event(max(candidates, key=lambda d: d.confidence))
                frame_count += 1
                elapsed = max(0.001, perf_counter() - started)
                self.on_frame(FrameResult(frame, last_detections, info,
                                          frame_count / elapsed, latency))
                if frame_period:
                    next_frame_at += frame_period
                    delay = next_frame_at - monotonic()
                    if delay > 0:
                        self._stop.wait(delay)
            self.on_state("Ready")
        except (VideoError, RuntimeError) as exc:
            self.on_error(str(exc))
            self.on_state("Error")
        finally:
            source.release()
            self._source = None

