from datetime import datetime, timezone

from pyroguard.detections import Detection
from pyroguard.events import EventStore


def test_event_store_round_trip(tmp_path):
    store = EventStore(tmp_path / "events.json")
    item = Detection("fire", 0.91, (1, 2, 30, 40), datetime.now(timezone.utc))
    assert store.record(item) > 0
    rows = store.recent()
    assert rows[0][1] == "fire"
    assert rows[0][2] == 0.91


def test_event_store_uses_json_records(tmp_path):
    path = tmp_path / "events.json"
    store = EventStore(path)
    item = Detection("smoke", 0.81, (4, 5, 40, 50), datetime.now(timezone.utc))

    store.record(item)

    assert path.read_text(encoding="utf-8").lstrip().startswith("[")
