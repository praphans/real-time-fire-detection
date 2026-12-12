"""Validated adapter for a real Ultralytics fire/smoke model."""

from pathlib import Path
from typing import Any

import numpy as np

from .config import DetectionConfig
from .detections import Detection, utc_now


class ModelError(RuntimeError):
    """Raised when a model cannot be loaded or is not fire/smoke trained."""


class UltralyticsFireSmokeDetector:
    """Load custom weights and expose only fire/smoke detections.

    Generic COCO weights are rejected because their class map does not contain
    both required classes.
    """

    def __init__(self, config: DetectionConfig):
        model_path = config.model_path
        if model_path is None:
            raise ModelError("No model weights configured")
        self.config = config
        self.model_path = model_path
        self.model: Any = None
        self.names: dict[int, str] = {}
        self.device = "cpu"
        self.load()

    def load(self) -> None:
        path = Path(self.model_path)
        if not path.is_file():
            raise ModelError(f"Model weights not found: {path}")
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise ModelError("ultralytics is not installed; run pip install -e .") from exc
        try:
            self.model = YOLO(str(path))
        except Exception as exc:  # library errors vary by backend
            raise ModelError(f"Unable to load model {path}: {exc}") from exc
        raw_names = getattr(self.model, "names", {})
        if isinstance(raw_names, list):
            raw_names = dict(enumerate(raw_names))
        self.names = {int(k): str(v) for k, v in dict(raw_names).items()}
        normalized = {self._normalize(v) for v in self.names.values()}
        if not {"fire", "smoke"}.issubset(normalized):
            raise ModelError(
                f"Model must expose both fire/flame and smoke classes; found {sorted(normalized)}"
            )
        self.device = self._select_device()

    @staticmethod
    def _normalize(value: str) -> str:
        value = value.strip().lower().replace("_", " ")
        if value in {"flame", "flames", "burning"}:
            return "fire"
        return value

    def _select_device(self) -> str:
        if self.config.device != "auto":
            return self.config.device
        try:
            import torch

            return "cuda:0" if torch.cuda.is_available() else "cpu"
        except ImportError:
            return "cpu"

    def predict(self, frame: np.ndarray) -> list[Detection]:
        if self.model is None:
            raise ModelError("Model is not loaded")
        try:
            results = self.model.predict(
                source=frame,
                conf=self.config.confidence_threshold,
                imgsz=self.config.inference_size,
                device=self.device,
                verbose=False,
            )
        except Exception as exc:
            raise ModelError(f"Inference failed: {exc}") from exc
        detections: list[Detection] = []
        for result in results:
            boxes = getattr(result, "boxes", None)
            if boxes is None:
                continue
            xyxy = boxes.xyxy.cpu().numpy()
            confidences = boxes.conf.cpu().numpy()
            classes = boxes.cls.cpu().numpy().astype(int)
            for coords, confidence, class_id in zip(xyxy, confidences, classes, strict=False):
                label = self._normalize(self.names.get(int(class_id), "unknown"))
                if label not in {"fire", "smoke"}:
                    continue
                x1, y1, x2, y2 = (max(0, int(round(float(v)))) for v in coords)
                detections.append(Detection(label, float(confidence), (x1, y1, x2, y2), utc_now()))
        return detections
