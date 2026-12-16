import io

import numpy as np
import pytest
from PIL import Image

from management import ml

from .conftest import make_image


def test_preprocess_scales_to_unit_range_and_model_shape():
    image = Image.new("RGB", (100, 80), (255, 128, 0))
    batch = ml.preprocess(image)
    assert batch.shape == (1, 500, 500, 3)
    assert batch.dtype == np.float32
    assert batch.max() <= 1.0 and batch.min() >= 0.0
    assert batch[0, 0, 0, 0] == pytest.approx(1.0)


def test_load_image_converts_rgba_and_palette_to_rgb():
    for mode in ("RGBA", "P", "L"):
        buf = io.BytesIO()
        Image.new(mode, (10, 10)).save(buf, format="PNG")
        buf.seek(0)
        assert ml.load_image(buf).mode == "RGB"


def test_load_image_rejects_garbage():
    with pytest.raises(ml.InvalidImageError):
        ml.load_image(io.BytesIO(b"definitely not an image"))


def test_load_image_rejects_unsupported_format():
    with pytest.raises(ml.InvalidImageError):
        ml.load_image(make_image(fmt="BMP"))


def test_predict_uses_argmax_not_exact_one():
    # The old code did list(pred).index(1.0) and crashed on any non-saturated output.
    ml.set_classifier(ml.FakeClassifier((0.2, 0.3, 0.5)))
    result = ml.predict_image(Image.new("RGB", (10, 10)))
    assert result.label == "healthy"
    assert result.confidence == pytest.approx(0.5)
    assert set(result.probabilities) == {"angular_leaf_spot", "bean_rust", "healthy"}


def test_low_confidence_is_flagged(settings):
    settings.ML_CONFIDENCE_THRESHOLD = 0.6
    ml.set_classifier(ml.FakeClassifier((0.4, 0.35, 0.25)))
    result = ml.predict_image(Image.new("RGB", (10, 10)))
    assert result.label == "angular_leaf_spot"
    assert not result.is_confident
