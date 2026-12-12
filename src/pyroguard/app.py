"""PyroGuard application bootstrap."""

from __future__ import annotations

import logging

from .main import PyroGuardApp


def main() -> None:
    """Configure logging and start the desktop application."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    PyroGuardApp().mainloop()


if __name__ == "__main__":
    main()
