# Installation

Windows PowerShell, from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pip install -e .
```

Place compatible custom fire/smoke weights at `models/fire_smoke.pt`, or use
**Select Model** in the application. The weights must expose both required
classes. No weights are included because their provenance and redistribution
license must be verified separately.

Start the desktop application:

```powershell
pyroguard
# or
python main.py
```

If PowerShell blocks activation, run the installed interpreter directly:
`.venv\Scripts\python.exe main.py`.

