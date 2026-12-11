"""Local SQLite detection event history."""

import sqlite3
from pathlib import Path
from threading import Lock

from .detections import Detection


class EventStore:
    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = Lock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS detection_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    x1 INTEGER NOT NULL, y1 INTEGER NOT NULL,
                    x2 INTEGER NOT NULL, y2 INTEGER NOT NULL,
                    acknowledged INTEGER NOT NULL DEFAULT 0
                )"""
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def record(self, detection: Detection) -> int:
        with self._lock, self._connect() as connection:
            cursor = connection.execute(
                """INSERT INTO detection_events
                (timestamp,event_type,confidence,x1,y1,x2,y2)
                VALUES (?,?,?,?,?,?,?)""",
                (detection.timestamp.isoformat(), detection.normalized_class,
                 detection.confidence, *detection.bbox),
            )
            return int(cursor.lastrowid)

    def recent(self, limit: int = 100) -> list[tuple]:
        with self._lock, self._connect() as connection:
            return connection.execute(
                "SELECT timestamp,event_type,confidence,acknowledged "
                "FROM detection_events ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()

