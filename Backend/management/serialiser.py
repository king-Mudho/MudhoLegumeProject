from django.contrib.auth import password_validation
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError as DjangoValidationError
from django.urls import reverse
from rest_framework import serializers

from .models import Diagnosis, Disease, Pesticide, Prevention


class UserRegistrationSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    confirm_password = serializers.CharField(write_only=True, style={"input_type": "password"})

    class Meta:
        model = User
        fields = ["username", "email", "password", "confirm_password"]

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("Username is already taken.")
        return value

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email is already registered.")
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        candidate = User(username=attrs["username"], email=attrs["email"])
        try:
            password_validation.validate_password(attrs["password"], user=candidate)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.messages)}) from exc
        return attrs

    def create(self, validated_data):
        validated_data.pop("confirm_password")
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
        )


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "date_joined", "is_staff"]
        read_only_fields = fields


class PreventionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prevention
        fields = ["id", "name", "disease", "description"]


class PesticideSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pesticide
        fields = ["id", "name", "disease", "description"]


class DiseaseSerializer(serializers.ModelSerializer):
    preventions = PreventionSerializer(many=True, read_only=True)
    pesticides = PesticideSerializer(many=True, read_only=True)

    class Meta:
        model = Disease
        fields = ["id", "label", "name", "cause", "cure", "preventions", "pesticides"]


class DiagnosisSerializer(serializers.ModelSerializer):
    disease = DiseaseSerializer(read_only=True)
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Diagnosis
        fields = [
            "id", "label", "confidence", "is_confident", "probabilities",
            "model_version", "created_at", "image_url", "disease",
        ]
        read_only_fields = fields

    def get_image_url(self, obj):
        if not obj.image:
            return None
        url = reverse("diagnosis-image", args=[obj.pk])
        request = self.context.get("request")
        return request.build_absolute_uri(url) if request else url
