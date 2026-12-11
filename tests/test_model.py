import pytest

from pyroguard.config import DetectionConfig
from pyroguard.model import ModelError, UltralyticsFireSmokeDetector


def test_model_requires_weights():
    with pytest.raises(ModelError, match="No model weights"):
        UltralyticsFireSmokeDetector(DetectionConfig())

