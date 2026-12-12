# Deployment

## Build

Install the development requirements and run the build script from the project
root:

```powershell
python build.py
```

This produces an onedir distribution at `dist\PyroGuard\PyroGuard.exe`.
For a single executable, run:

```powershell
python build.py --onefile
```

The build includes available model, audio, image, and sample-video resources.
Model weights remain optional at build time; the application reports a clear
waiting state when no compatible weights are present.

## Runtime data

The executable does not write mutable data beside its installation. Event
history is written to `%LOCALAPPDATA%\PyroGuard\events.json`. Existing
`events.sqlite3` data is retained as legacy data and is not deleted or opened
by the standardized application.

## Distribution checks

Before distributing a build, verify the generated executable exists, launch it
on a clean Windows machine, provide compatible `fire_smoke.pt` weights, and
confirm video decoding, detection, alert sound, and event history behavior.
