# Architecture

```text
OpenCV source (file / camera)
          |
          v
background DetectionEngine ----> Tkinter UI (thread-safe callbacks)
          |                         |
          v                         +--> rendered boxes / metrics
validated Ultralytics adapter       +--> AlertManager -> Windows sound
          |
          v
TemporalAnalyzer -> EventStore (local SQLite)
```

The GUI never performs model inference. The engine owns source cleanup and
reports state, frames, errors, and measurements through callbacks. Model
weights are supplied by the user and must contain both fire/flame and smoke
classes. No server, cloud service, remote database, or authentication layer is
used.

