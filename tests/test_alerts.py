from datetime import datetime, timezone

from pyroguard.alerts import AlertManager
from pyroguard.detections import Detection


def test_alarm_is_rate_limited(monkeypatch):
    calls = []
    monkeypatch.setattr(AlertManager, "_play", staticmethod(lambda kind: calls.append(kind)))
    manager = AlertManager(cooldown_seconds=60)
    item = Detection("fire", 0.9, (0, 0, 1, 1), datetime.now(timezone.utc))
    assert manager.process(item) is True
    assert manager.process(item) is False
    assert calls == ["fire"]


def test_acknowledgement_suppresses_alarm(monkeypatch):
    calls = []
    monkeypatch.setattr(AlertManager, "_play", staticmethod(lambda kind: calls.append(kind)))
    manager = AlertManager()
    manager.acknowledge()
    item = Detection("smoke", 0.8, (0, 0, 1, 1), datetime.now(timezone.utc))
    assert manager.process(item) is False
    assert calls == []
