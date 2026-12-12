"""Centralized resource and mutable-data paths."""

from __future__ import annotations

import os
import sys
from pathlib import Path

APP_NAME = "PyroGuard"


def project_root() -> Path:
    """Return the source checkout root when running from source."""
    return Path(__file__).resolve().parents[3]


def resource_path(*parts: str) -> Path:
    """Resolve a read-only bundled resource or source-checkout file."""
    bundle_root = getattr(sys, "_MEIPASS", None)
    base = Path(bundle_root) if bundle_root else project_root()
    return base.joinpath(*parts)


def user_data_directory() -> Path:
    """Return the platform user-data directory for mutable application data."""
    if os.name == "nt":
        root = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    else:
        root = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return root / APP_NAME


def event_store_path() -> Path:
    """Return the JSON event history path outside the installation directory."""
    return user_data_directory() / "events.json"
