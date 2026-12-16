import io

import pytest
from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.management import call_command
from PIL import Image
from rest_framework.test import APIClient

from management import ml


@pytest.fixture(autouse=True)
def _isolated(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "media"
    settings.ML_BACKEND = "fake"
    ml.set_classifier(ml.FakeClassifier((0.05, 0.9, 0.05)))
    cache.clear()  # reset throttle counters
    yield
    ml.set_classifier(None)


@pytest.fixture
def seeded(db):
    call_command("seed_diseases", verbosity=0)


@pytest.fixture
def user(db):
    return User.objects.create_user("farmer", "farmer@example.com", "S3cure-pass-123")


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def auth_client(client, user):
    client.force_authenticate(user)
    return client


def make_image(fmt="JPEG", size=(64, 48), color=(30, 140, 60)):
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format=fmt)
    buf.seek(0)
    buf.name = f"leaf.{fmt.lower()}"
    return buf
