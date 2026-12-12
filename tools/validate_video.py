"""Run real fire/smoke inference over a video without exporting video frames."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from time import perf_counter

import cv2

from pyroguard.config import DetectionConfig
from pyroguard.model import UltralyticsFireSmokeDetector
from pyroguard.temporal import TemporalAnalyzer


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument(
        "--stride", type=int, default=15, help="Run inference on every Nth decoded frame"
    )
    parser.add_argument("--confidence", type=float, default=0.25)
    parser.add_argument("--imgsz", type=int, default=640)
    args = parser.parse_args()
    if args.stride < 1:
        parser.error("--stride must be positive")

    config = DetectionConfig(
        model_path=args.model, confidence_threshold=args.confidence, inference_size=args.imgsz
    )
    detector = UltralyticsFireSmokeDetector(config)
    temporal = TemporalAnalyzer(persistence_frames=2)
    capture = cv2.VideoCapture(str(args.video))
    if not capture.isOpened():
        raise SystemExit(f"Unable to open video: {args.video}")

    reported_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0)
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    decoded = 0
    processed = 0
    detections = 0
    class_frames: Counter[str] = Counter()
    class_detections: Counter[str] = Counter()
    confidence_max: dict[str, float] = {}
    confidence_sum: dict[str, float] = {}
    latency_sum = 0.0
    latency_max = 0.0
    first_frame: dict[str, int] = {}
    last_frame: dict[str, int] = {}
    temporal_events: Counter[str] = Counter()
    started = perf_counter()
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        frame_index = decoded
        decoded += 1
        if frame_index % args.stride:
            continue
        inference_started = perf_counter()
        predictions = detector.predict(frame)
        latency_ms = (perf_counter() - inference_started) * 1000
        latency_sum += latency_ms
        latency_max = max(latency_max, latency_ms)
        processed += 1
        stable = temporal.update(predictions)
        for kind in stable.newly_active:
            temporal_events[kind] += 1
        present: set[str] = set()
        for detection in predictions:
            kind = detection.normalized_class
            detections += 1
            present.add(kind)
            class_detections[kind] += 1
            confidence_sum[kind] = confidence_sum.get(kind, 0.0) + detection.confidence
            confidence_max[kind] = max(confidence_max.get(kind, 0.0), detection.confidence)
            first_frame.setdefault(kind, frame_index)
            last_frame[kind] = frame_index
        for kind in present:
            class_frames[kind] += 1
    capture.release()
    wall_seconds = perf_counter() - started
    output = {
        "video": {
            "path": str(args.video),
            "width": width,
            "height": height,
            "fps": fps,
            "reported_frame_count": reported_frames,
            "decoded_frame_count": decoded,
            "duration_seconds": decoded / fps if fps else 0.0,
        },
        "model": {
            "path": str(args.model),
            "device": detector.device,
            "classes": detector.names,
        },
        "configuration": {
            "stride": args.stride,
            "confidence": args.confidence,
            "imgsz": args.imgsz,
        },
        "performance": {
            "processed_frames": processed,
            "wall_seconds": wall_seconds,
            "end_to_end_decode_inference_fps": decoded / wall_seconds if wall_seconds else 0.0,
            "inference_fps": processed / wall_seconds if wall_seconds else 0.0,
            "average_inference_latency_ms": latency_sum / processed if processed else 0.0,
            "peak_inference_latency_ms": latency_max,
        },
        "detections": {
            "total_boxes": detections,
            "frames_by_class": dict(class_frames),
            "boxes_by_class": dict(class_detections),
            "average_confidence_by_class": {
                kind: confidence_sum[kind] / class_detections[kind] for kind in class_detections
            },
            "maximum_confidence_by_class": confidence_max,
            "first_frame_by_class": first_frame,
            "last_frame_by_class": last_frame,
            "temporal_alert_events": dict(temporal_events),
        },
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
