from datetime import datetime, timezone

from pyroguard.detections import Detection
from pyroguard.temporal import TemporalAnalyzer


def detection(kind="fire"):
    return Detection(kind, 0.9, (1, 2, 10, 20), datetime.now(timezone.utc))


def test_persistence_requires_configured_frames():
    analyzer = TemporalAnalyzer(persistence_frames=2)
    assert analyzer.update([detection()]).newly_active == set()
    assert analyzer.update([detection()]).newly_active == {"fire"}


def test_missing_frames_clear_active_state():
    analyzer = TemporalAnalyzer(persistence_frames=1, max_missing_frames=2)
    analyzer.update([detection("smoke")])
    analyzer.update([])
    assert "smoke" not in analyzer.update([]).active_types

