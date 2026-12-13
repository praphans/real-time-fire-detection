# PyroGuard

A fire and smoke detection application for video files and cameras. It uses
Python, OpenCV, and a compatible Ultralytics model trained to detect fire and
smoke.

## Screenshots

### Automatic monitoring dashboard

<p align="center">
  <img src="img.jpg" alt="Automatic monitoring dashboard" width="100%">
</p>

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pip install -e .
```

## Run

```powershell
python main.py
```

If the virtual environment is not activated, run the virtual environment's
Python directly:

```powershell
.\.venv\Scripts\python.exe main.py
```

## Testing

```powershell
python -m pytest
```

## Build

The default build creates an onedir Windows distribution:

```powershell
python build.py
```

Use `python build.py --onefile` for a single executable. Build output is
written to `dist\`; user event history and logs are stored under
`%LOCALAPPDATA%\PyroGuard` rather than beside the executable.

## Required files

- Place a compatible model at `models/fire_smoke.pt`.
- Place the default video at `Security-Fire.mp4`.
- The alarm sound uses `mixkit-classic-alarm-995.wav` (optional).

When the model and video are available, the application starts detection
automatically. You can select another video, camera, or model from the
application menu.
