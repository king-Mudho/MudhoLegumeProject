import pytest
from django.contrib.auth.models import User
from django.urls import reverse

from management import ml
from management.models import Diagnosis, Disease

from .conftest import make_image

pytestmark = pytest.mark.django_db


# --- Auth -----------------------------------------------------------------

def test_register_creates_user_with_hashed_password(client):
    resp = client.post(
        "/api/register/",
        {"username": "newbie", "email": "New@Example.com",
         "password": "Gr33n-beans!", "confirm_password": "Gr33n-beans!"},
        format="json",
    )
    assert resp.status_code == 201, resp.content
    user = User.objects.get(username="newbie")
    assert user.email == "new@example.com"
    assert user.check_password("Gr33n-beans!")


def test_register_rejects_mismatched_passwords_with_readable_message(client):
    resp = client.post(
        "/api/register/",
        {"username": "x1", "email": "x1@example.com", "password": "Gr33n-beans!", "confirm_password": "other-pass-1"},
        format="json",
    )
    assert resp.status_code == 400
    assert "do not match" in resp.json()["message"]


def test_register_enforces_password_policy(client):
    resp = client.post(
        "/api/register/",
        {"username": "x2", "email": "x2@example.com", "password": "123", "confirm_password": "123"},
        format="json",
    )
    assert resp.status_code == 400
    assert "password" in resp.json()


def test_register_rejects_duplicate_email(client, user):
    resp = client.post(
        "/api/register/",
        {"username": "other", "email": "FARMER@example.com",
         "password": "Gr33n-beans!", "confirm_password": "Gr33n-beans!"},
        format="json",
    )
    assert resp.status_code == 400
    assert "email" in resp.json()


def test_token_obtain_refresh_and_logout(client, user):
    resp = client.post("/api/token/", {"username": "farmer", "password": "S3cure-pass-123"}, format="json")
    assert resp.status_code == 200
    tokens = resp.json()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    assert client.get("/api/me/").json()["username"] == "farmer"

    refreshed = client.post("/api/token/refresh/", {"refresh": tokens["refresh"]}, format="json")
    assert refreshed.status_code == 200
    new_refresh = refreshed.json()["refresh"]
    # Rotated refresh tokens are blacklisted, so the old one can't be reused.
    assert client.post("/api/token/refresh/", {"refresh": tokens["refresh"]}, format="json").status_code == 401
    assert client.post("/api/token/logout/", {"refresh": new_refresh}, format="json").status_code == 200
    assert client.post("/api/token/refresh/", {"refresh": new_refresh}, format="json").status_code == 401


# --- Diagnosis ------------------------------------------------------------

def test_upload_requires_authentication(client):
    resp = client.post("/api/upload/image/", {"image": make_image()}, format="multipart")
    assert resp.status_code == 401


def test_upload_returns_diagnosis_with_disease_info(auth_client, seeded, user):
    resp = auth_client.post("/api/upload/image/", {"image": make_image()}, format="multipart")
    assert resp.status_code == 200, resp.content
    body = resp.json()
    # Legacy keys still present for already-installed apps.
    assert body["p"] == "Bean Rust"
    assert body["s"] == pytest.approx(0.9)
    assert body["disease"]["label"] == "bean_rust"
    assert body["disease"]["preventions"]
    assert body["diagnosis"]["is_confident"] is True
    assert body["usage"]["used_last_24h"] == 1

    diagnosis = Diagnosis.objects.get()
    assert diagnosis.user == user
    assert diagnosis.disease.label == "bean_rust"
    # Stored under a random name, never the client-supplied one.
    assert "leaf" not in diagnosis.image.name


def test_healthy_prediction_has_no_disease(auth_client, seeded):
    ml.set_classifier(ml.FakeClassifier((0.01, 0.02, 0.97)))
    body = auth_client.post("/api/upload/image/", {"image": make_image()}, format="multipart").json()
    assert body["p"] == "Healthy"
    assert body["disease"] is None


def test_upload_rejects_missing_and_invalid_files(auth_client):
    assert auth_client.post("/api/upload/image/", {}, format="multipart").status_code == 400
    from django.core.files.uploadedfile import SimpleUploadedFile

    bogus = SimpleUploadedFile("evil.jpg", b"<?php echo 1; ?>", content_type="image/jpeg")
    resp = auth_client.post("/api/upload/image/", {"image": bogus}, format="multipart")
    assert resp.status_code == 400
    assert "valid image" in resp.json()["message"]


def test_upload_rejects_oversized_files(auth_client, settings):
    settings.MAX_UPLOAD_SIZE = 100
    resp = auth_client.post("/api/upload/image/", {"image": make_image(size=(400, 400))}, format="multipart")
    assert resp.status_code == 400


def test_daily_quota_is_enforced(auth_client, settings):
    settings.DIAGNOSIS_DAILY_QUOTA = 2
    for _ in range(2):
        assert auth_client.post("/api/upload/image/", {"image": make_image()}, format="multipart").status_code == 200
    resp = auth_client.post("/api/upload/image/", {"image": make_image()}, format="multipart")
    assert resp.status_code == 429
    assert "limit" in resp.json()["message"].lower()


def test_model_failure_returns_503(auth_client):
    class Broken:
        def predict(self, batch):
            raise RuntimeError("boom")

    ml.set_classifier(Broken())
    resp = auth_client.post("/api/upload/image/", {"image": make_image()}, format="multipart")
    assert resp.status_code == 503
    assert Diagnosis.objects.count() == 0


def test_history_is_private_to_each_user(auth_client, user):
    from rest_framework.test import APIClient

    client = APIClient()
    auth_client.post("/api/upload/image/", {"image": make_image()}, format="multipart")
    diagnosis = Diagnosis.objects.get()

    other = User.objects.create_user("other", "o@example.com", "Another-pass-9")
    client.force_authenticate(other)
    assert client.get("/api/diagnoses/").json()["count"] == 0
    assert client.get(f"/api/diagnoses/{diagnosis.id}/").status_code == 404
    assert client.get(f"/api/diagnoses/{diagnosis.id}/image/").status_code == 404

    listing = auth_client.get("/api/diagnoses/").json()
    assert listing["count"] == 1
    image_resp = auth_client.get(f"/api/diagnoses/{diagnosis.id}/image/")
    assert image_resp.status_code == 200
    image_resp.close()

    assert auth_client.delete(f"/api/diagnoses/{diagnosis.id}/").status_code == 204
    assert Diagnosis.objects.count() == 0


# --- Knowledge base, health, SPA ------------------------------------------

def test_disease_catalog_is_public(client, seeded):
    resp = client.get("/api/diseases/")
    assert resp.status_code == 200
    assert {d["label"] for d in resp.json()} == {"angular_leaf_spot", "bean_rust"}
    assert client.get("/api/diseases/bean_rust/").json()["name"] == "Bean Rust"


def test_seed_is_idempotent(seeded):
    from django.core.management import call_command

    call_command("seed_diseases", verbosity=0)
    assert Disease.objects.count() == 2


def test_health(client):
    resp = client.get("/api/health/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_unknown_api_route_is_404_json_not_spa(client):
    resp = client.get("/api/does-not-exist/")
    assert resp.status_code == 404


def test_error_payload_has_message(client):
    resp = client.get(reverse("me"))
    assert resp.status_code == 401
    assert resp.json()["message"]
