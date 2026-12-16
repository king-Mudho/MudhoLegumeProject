"""Bean leaf disease classifier.

The Keras model is loaded once per process (lazily, thread-safe) instead of on
every request. Pre-processing mirrors the training pipeline in
``Train/train.ipynb``: RGB, 500x500, pixel values scaled to [0, 1].
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass
from typing import BinaryIO, Protocol

import numpy as np
from django.conf import settings
from PIL import Image, ImageOps, UnidentifiedImageError

logger = logging.getLogger(__name__)

ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_IMAGE_PIXELS = 40_000_000  # guards against decompression bombs
Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS


class InvalidImageError(ValueError):
    """Raised when the uploaded file is not an acceptable image."""


@dataclass(frozen=True)
class Prediction:
    label: str
    confidence: float
    probabilities: dict[str, float]
    model_version: str

    @property
    def is_confident(self) -> bool:
        return self.confidence >= settings.ML_CONFIDENCE_THRESHOLD


class Classifier(Protocol):
    def predict(self, batch: np.ndarray) -> np.ndarray: ...


def load_image(fileobj: BinaryIO) -> Image.Image:
    """Open, validate and normalise an uploaded image (EXIF rotation, RGB)."""
    try:
        with Image.open(fileobj) as probe:
            fmt = probe.format
            probe.verify()  # detects truncated / corrupt files
        fileobj.seek(0)
        image = Image.open(fileobj)
        image.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise InvalidImageError("The file is not a valid image.") from exc

    if fmt not in ALLOWED_IMAGE_FORMATS:
        raise InvalidImageError(
            f"Unsupported image format {fmt!r}. Use JPEG, PNG or WEBP."
        )
    image = ImageOps.exif_transpose(image)
    return image.convert("RGB")


def preprocess(image: Image.Image) -> np.ndarray:
    """Return a (1, H, W, 3) float32 batch scaled to [0, 1]."""
    width, height = settings.ML_INPUT_SIZE
    resized = image.resize((width, height), Image.Resampling.BILINEAR)
    array = np.asarray(resized, dtype=np.float32) / 255.0
    return np.expand_dims(array, axis=0)


class _KerasClassifier:
    def __init__(self, path):
        import tensorflow as tf  # imported lazily: heavy dependency

        logger.info("Loading disease model from %s", path)
        self._model = tf.keras.models.load_model(str(path), compile=False)

    def predict(self, batch: np.ndarray) -> np.ndarray:
        return np.asarray(self._model(batch, training=False))


class FakeClassifier:
    """Deterministic stand-in used in tests and CI (no TensorFlow needed)."""

    def __init__(self, probabilities=(0.05, 0.9, 0.05)):
        self.probabilities = np.asarray([probabilities], dtype=np.float32)

    def predict(self, batch: np.ndarray) -> np.ndarray:
        return self.probabilities


_classifier: Classifier | None = None
_lock = threading.Lock()


def get_classifier() -> Classifier:
    global _classifier
    if _classifier is None:
        with _lock:
            if _classifier is None:
                if settings.ML_BACKEND == "fake":
                    _classifier = FakeClassifier()
                else:
                    _classifier = _KerasClassifier(settings.ML_MODEL_PATH)
    return _classifier


def set_classifier(classifier: Classifier | None) -> None:
    """Override the process-wide classifier (used by tests)."""
    global _classifier
    _classifier = classifier


def predict_image(image: Image.Image) -> Prediction:
    raw = get_classifier().predict(preprocess(image))[0]
    probs = np.asarray(raw, dtype=np.float64)
    # The model ends in softmax already; only renormalise defensively.
    total = probs.sum()
    if total > 0:
        probs = probs / total
    labels = settings.ML_CLASS_LABELS
    best = int(np.argmax(probs))
    return Prediction(
        label=labels[best],
        confidence=float(probs[best]),
        probabilities={label: round(float(p), 4) for label, p in zip(labels, probs, strict=True)},
        model_version=settings.ML_MODEL_VERSION,
    )
