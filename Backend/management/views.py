import logging
from datetime import timedelta

from django.conf import settings
from django.db import connection, transaction
from django.http import FileResponse, Http404
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
    throttle_classes,
)
from rest_framework.exceptions import Throttled, ValidationError
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.views import TokenObtainPairView

from . import ml
from .models import Diagnosis, Disease
from .serialiser import (
    DiagnosisSerializer,
    DiseaseSerializer,
    UserRegistrationSerializer,
    UserSerializer,
)

logger = logging.getLogger(__name__)

HUMAN_LABELS = {
    "angular_leaf_spot": "Angular Leaf Spot",
    "bean_rust": "Bean Rust",
    "healthy": "Healthy",
}


class AuthThrottleMixin:
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"


class ThrottledTokenObtainPairView(AuthThrottleMixin, TokenObtainPairView):
    pass


class UserRegistrationView(AuthThrottleMixin, generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        logger.info("user registered id=%s", user.id)
        return Response(
            {"message": "User created successfully.", "user_id": user.id},
            status=status.HTTP_201_CREATED,
        )


class MeView(generics.RetrieveAPIView):
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user

    def retrieve(self, request, *args, **kwargs):
        data = self.get_serializer(request.user).data
        data["usage"] = usage_for(request.user)
        return Response(data)


def usage_for(user):
    quota = settings.DIAGNOSIS_DAILY_QUOTA
    since = timezone.now() - timedelta(days=1)
    used = Diagnosis.objects.filter(user=user, created_at__gte=since).count()
    unlimited = quota == 0 or user.is_staff
    return {
        "daily_quota": None if unlimited else quota,
        "used_last_24h": used,
        "remaining": None if unlimited else max(quota - used, 0),
    }


class DiagnosisCreateView(APIView):
    """POST an image (multipart field ``image``) and get a diagnosis back."""

    parser_classes = [MultiPartParser, FormParser]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "diagnosis"

    def post(self, request):
        upload = request.FILES.get("image")
        if not upload:
            raise ValidationError({"image": "No image uploaded."})
        if upload.size > settings.MAX_UPLOAD_SIZE:
            raise ValidationError(
                {"image": f"Image too large (max {settings.MAX_UPLOAD_SIZE // (1024 * 1024)} MB)."}
            )

        usage = usage_for(request.user)
        if usage["remaining"] == 0:
            raise Throttled(detail="Daily diagnosis limit reached. Upgrade your plan or try again tomorrow.")

        try:
            image = ml.load_image(upload)
        except ml.InvalidImageError as exc:
            raise ValidationError({"image": str(exc)}) from exc

        try:
            prediction = ml.predict_image(image)
        except Exception:
            logger.exception("model inference failed")
            return Response(
                {"detail": "The diagnosis service is temporarily unavailable."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        disease = (
            Disease.objects.prefetch_related("preventions", "pesticides")
            .filter(label=prediction.label)
            .first()
        )
        upload.seek(0)
        diagnosis = Diagnosis(
            user=request.user,
            label=prediction.label,
            confidence=prediction.confidence,
            probabilities=prediction.probabilities,
            is_confident=prediction.is_confident,
            disease=disease,
            model_version=prediction.model_version,
        )
        diagnosis.image.save(upload.name or "upload.jpg", upload, save=False)
        diagnosis.save()
        logger.info(
            "diagnosis id=%s user=%s label=%s confidence=%.3f",
            diagnosis.id, request.user.id, prediction.label, prediction.confidence,
        )

        disease_data = DiseaseSerializer(disease).data if disease else None
        body = {
            # Backwards-compatible keys used by app versions <= 0.0.1
            "p": HUMAN_LABELS.get(prediction.label, prediction.label),
            "s": round(prediction.confidence, 4),
            "disease": disease_data,
            "pesticides": disease_data["pesticides"] if disease_data else None,
            "prevention": disease_data["preventions"] if disease_data else None,
            # Structured result
            "diagnosis": DiagnosisSerializer(diagnosis, context={"request": request}).data,
            "usage": usage_for(request.user),
        }
        return Response(body, status=status.HTTP_200_OK)


class DiagnosisListView(generics.ListAPIView):
    serializer_class = DiagnosisSerializer

    def get_queryset(self):
        return (
            Diagnosis.objects.filter(user=self.request.user)
            .select_related("disease")
            .prefetch_related("disease__preventions", "disease__pesticides")
        )


class DiagnosisDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = DiagnosisSerializer

    def get_queryset(self):
        return Diagnosis.objects.filter(user=self.request.user)

    def perform_destroy(self, instance):
        storage, name = instance.image.storage, instance.image.name
        instance.delete()

        def remove_file():
            try:
                if name:
                    storage.delete(name)
            except OSError:
                logger.warning("could not delete image file %s", name, exc_info=True)

        transaction.on_commit(remove_file)


@api_view(["GET"])
@authentication_classes([JWTAuthentication, SessionAuthentication])
def diagnosis_image(request, pk):
    """Serve a diagnosis image to its owner (or staff, for the admin preview)."""
    queryset = Diagnosis.objects.all() if request.user.is_staff else Diagnosis.objects.filter(user=request.user)
    try:
        diagnosis = queryset.get(pk=pk)
    except (Diagnosis.DoesNotExist, ValueError) as exc:
        raise Http404 from exc
    if not diagnosis.image:
        raise Http404
    return FileResponse(diagnosis.image.open("rb"))


class DiseaseListView(generics.ListAPIView):
    queryset = Disease.objects.prefetch_related("preventions", "pesticides")
    serializer_class = DiseaseSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


class DiseaseDetailView(generics.RetrieveAPIView):
    queryset = Disease.objects.prefetch_related("preventions", "pesticides")
    serializer_class = DiseaseSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "label"


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
@throttle_classes([])
def health(request):
    """Liveness/readiness probe for load balancers and uptime monitors."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        db_ok = True
    except Exception:
        logger.exception("health check: database unavailable")
        db_ok = False
    model_ok = settings.ML_BACKEND == "fake" or settings.ML_MODEL_PATH.exists()
    healthy = db_ok and model_ok
    return Response(
        {"status": "ok" if healthy else "degraded", "database": db_ok, "model": model_ok,
         "model_version": settings.ML_MODEL_VERSION},
        status=status.HTTP_200_OK if healthy else status.HTTP_503_SERVICE_UNAVAILABLE,
    )
