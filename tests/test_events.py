from datetime import datetime, timezone

from pyroguard.detections import Detection
from pyroguard.events import EventStore


def test_event_store_round_trip(tmp_path):
    store = EventStore(tmp_path / "events.sqlite3")
    item = Detection("fire", .91, (1, 2, 30, 40), datetime.now(timezone.utc))
    assert store.record(item) > 0
    rows = store.recent()
    assert rows[0][1] == "fire"
    assert rows[0][2] == .91

