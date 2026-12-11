import importlib.util

import pytest

from pyroguard.video import OpenCVSource, VideoError


@pytest.mark.skipif(importlib.util.find_spec("cv2") is None, reason="opencv not installed")
def test_invalid_video_is_rejected(tmp_path):
    invalid = tmp_path / "invalid.mp4"
    invalid.write_bytes(b"not a video")
    with pytest.raises(VideoError):
        OpenCVSource(str(invalid)).open()

