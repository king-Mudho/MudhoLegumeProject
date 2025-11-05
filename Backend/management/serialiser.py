from rest_framework import serializers
from .models import Disease, Prevention, Pesticide
# serializers.py
from django.contrib.auth.models import User
from rest_framework import serializers

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'confirm_password']

    def create(self, validated_data):
        if validated_data['password'] != validated_data['confirm_password']:
            raise serializers.ValidationError({"password": "Passwords do not match."})

        user = User(
            username=validated_data['username'],
            email=validated_data['email']
        )
        user.set_password(validated_data['password'])
        user.save()
        return user

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username is already taken.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email is already registered.")
        return value


class PreventionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prevention
        fields = ['id', 'name', 'disease', 'description']

class PesticideSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pesticide
        fields = ['id', 'name', 'disease', 'description']

class DiseaseSerializer(serializers.ModelSerializer):
    preventions = PreventionSerializer(many=True, read_only=True)
    pesticides = PesticideSerializer(many=True, read_only=True)

    class Meta:
        model = Disease
        fields = ['id', 'name', 'cause', 'cure', 'preventions', 'pesticides']
