import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class Disease(models.Model):
    # Machine label emitted by the classifier, e.g. "bean_rust".
    label = models.SlugField(max_length=64, unique=True, null=True, blank=True)
    name = models.CharField(max_length=255)
    cause = models.TextField()
    cure = models.TextField()

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Prevention(models.Model):
    name = models.CharField(max_length=255)
    disease = models.ForeignKey(Disease, related_name="preventions", on_delete=models.CASCADE)
    description = models.TextField()

    def __str__(self):
        return f"{self.name} prevention for {self.disease.name}"


class Pesticide(models.Model):
    name = models.CharField(max_length=255)
    disease = models.ForeignKey(Disease, related_name="pesticides", on_delete=models.CASCADE)
    description = models.TextField()

    def __str__(self):
        return f"{self.name} pesticide for {self.disease.name}"


def diagnosis_upload_to(instance, filename):
    # Never trust the client file name; keep only a safe extension.
    ext = (filename.rsplit(".", 1)[-1] if "." in filename else "jpg").lower()[:5]
    return f"diagnoses/{instance.created_at:%Y/%m}/{uuid.uuid4().hex}.{ext}"


class Diagnosis(models.Model):
    """One image analysis by a user: the audit trail and the user's history."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="diagnoses", on_delete=models.CASCADE
    )
    image = models.ImageField(upload_to=diagnosis_upload_to)
    label = models.CharField(max_length=64)
    confidence = models.FloatField()
    probabilities = models.JSONField(default=dict)
    is_confident = models.BooleanField(default=True)
    disease = models.ForeignKey(
        Disease, null=True, blank=True, related_name="diagnoses", on_delete=models.SET_NULL
    )
    model_version = models.CharField(max_length=64)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "-created_at"])]
        verbose_name_plural = "diagnoses"

    def __str__(self):
        return f"{self.user} - {self.label} ({self.confidence:.0%})"
