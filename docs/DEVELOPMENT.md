# Development

## Environment

Use the project virtual environment on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pip install -e .
```

## Commands

```powershell
python main.py
python -m pytest
ruff check .
mypy src tests tools
```

The application is local-only. Detection events are persisted as JSON under
`%LOCALAPPDATA%\PyroGuard\events.json`; no database is required. Keep model
weights and sample videos out of Git unless their licensing and size are
approved.

## Coding standards

Use PEP 8, PEP 257, and type annotations for new public functions. Keep UI,
inference, persistence, and platform operations separated. Add a focused test
for behavior changes before implementation and run the full test suite after
refactoring.
