# Security-Fire.mp4 validation

## Status

**COMPLETED for the available local CPU environment.** The source video was
not modified. OpenCV decoded the complete readable stream, the application
model adapter loaded real fire/smoke weights, and real inference was run over
the full video at one sampled frame per second.

## Test environment

- Windows workstation, Python 3.12.10.
- CPU execution (`torch.cuda.is_available()` was false).
- OpenCV 5.1.0.95, Ultralytics 8.4.233, PyTorch 2.15.0.
- Model: `rabahdev/fire-smoke-yolov8n`, `best.pt`.
- Model classes: `smoke`, `fire`.
- Model license: AGPL-3.0; see [MODEL_TRAINING.md](MODEL_TRAINING.md).

## Video and configuration

- Input: `Security-Fire.mp4`, 1280x720, 29.970 FPS.
- OpenCV-reported frames: 9,459.
- Sequentially decoded frames: 9,456.
- Duration from decoded frames: 315.515 seconds.
- Inference: every 30th frame, 316 processed frames total (approximately 1 FPS).
- Confidence threshold: 0.25.
- Inference size: 640.
- Device: CPU.

## Measured inference results

| Measurement | Result |
| --- | ---: |
| Processed frames | 316 |
| Total boxes | 203 |
| Frames with fire | 100 |
| Frames with smoke | 82 |
| Fire boxes | 112 |
| Smoke boxes | 91 |
| Average fire confidence | 0.554 |
| Average smoke confidence | 0.367 |
| Maximum fire confidence | 0.850 |
| Maximum smoke confidence | 0.686 |
| Average inference latency | 117.1 ms |
| Peak inference latency | 3,595.2 ms |
| Inference throughput | 4.23 sampled FPS |
| Temporal fire alert transitions | 7 |
| Temporal smoke alert transitions | 7 |

The full raw run can be reproduced with:

```powershell
.\\.venv\\Scripts\\python.exe tools\\validate_video.py .\\Security-Fire.mp4 `
  --model .\\models\\fire_smoke.pt --stride 30 --confidence 0.25 --imgsz 640
```

## Observations against reviewed frames

- The opening sample has no obvious fire and produced no detection.
- The early section contains a small flame in the lower-right camera area.
  The model produced smoke detections in nearby frames and did not consistently
  identify the smallest visible flame.
- Once the flame became larger, fire detections appeared and persisted through
  much of the visible fire/smoke section.
- Dense smoke was detected in part of the transition, but smoke confidence was
  lower than fire confidence.
- The late blue end screen produced no detections.

## Qualitative classification

No ground-truth annotations exist for this video, so these are not accuracy
metrics:

- **True-positive observations:** larger visible flames coincided with fire
  boxes in representative middle frames.
- **Potential false positives:** smoke boxes appeared around cabinet/stair
  regions before the flame was visually obvious; these may be true thin smoke
  or false positives and require frame-by-frame annotation.
- **False-negative observations:** the smallest early flame and several
  low-light/IR-looking frames were not consistently detected.
- **True-negative observation:** the final blue screen had no detections.

## Alerts and application behavior

Unit tests confirm temporal persistence and alarm cooldown/acknowledgement. The
real inference run produced seven fire and seven smoke temporal alert
transitions with two-frame persistence; audio calls were not emitted during
the headless run. A separate four-frame end-to-end engine smoke test completed
with `Monitoring` and `Ready` states and no errors.
The desktop alert path uses the local `mixkit-classic-alarm-995.wav` file with
asynchronous Windows `winsound`; the file was verified present at runtime.
Actual audible playback is environment-dependent and was not recorded as an
audio measurement in this headless validation run. GUI rendering and
stop/restart were statically checked but not automated through a desktop UI
harness.

## Limitations

The model's published D-Fire benchmark is not a guarantee for this CCTV video.
The one-FPS screening run is not a substitute for a fully annotated,
frame-level accuracy evaluation. CPU peak latency indicates that GPU
acceleration or a smaller/exported model is needed for guaranteed 8-FPS
inference under all scenes on this CPU.

