# PyroGuard project audit

## Audit date

2026-12-11. The audit was performed before implementation changes.

## Verified repository state

The repository initially contained only a 58-byte README and the untracked
`Security-Fire.mp4` input. There were no Python files, dependency manifests,
tests, model weights, GUI, video reader, inference pipeline, alert manager,
event database, or documentation beyond the README. The Git branch was clean
apart from the intentionally untracked video.

## Resulting implementation

The new implementation is intentionally local-only and modular:

- `src/pyroguard/video.py`: OpenCV file/camera source and non-destructive inspection.
- `src/pyroguard/model.py`: Ultralytics custom-weight loader with required fire and smoke class validation.
- `src/pyroguard/temporal.py`: persistence and disappearance filtering.
- `src/pyroguard/engine.py`: background inference worker and metrics.
- `src/pyroguard/alerts.py`: Windows asynchronous sound alerts with cooldown and acknowledgement.
- `src/pyroguard/events.py`: local JSON event history. The previous ignored
  SQLite file is retained as legacy user data and is not opened by the app.
- `src/pyroguard/main.py`: Tkinter desktop UI.

The application fails closed when weights are absent or do not expose both
fire/flame and smoke classes. Runtime validation later supplied the ignored
local weights `models/fire_smoke.pt` from the AGPL-3.0 model documented in
`docs/MODEL_TRAINING.md`; the weights are not committed to Git.

## Validation update

The initially missing Python/OpenCV/Ultralytics runtime was installed in the
local virtual environment. The test suite now passes, the video is sequentially
decodable, and real CPU inference has been run over the complete readable
video stream. Remaining limitations are the absence of frame-level ground
truth and automated desktop GUI/audio harness coverage; see
`docs/SECURITY_FIRE_VIDEO_VALIDATION.md`.

