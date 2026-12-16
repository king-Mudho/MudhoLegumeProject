from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health, name="health"),
    path("register/", views.UserRegistrationView.as_view(), name="register"),
    path("me/", views.MeView.as_view(), name="me"),
    # Diagnoses. "upload/image/" is kept for app versions that already shipped.
    path("upload/image/", views.DiagnosisCreateView.as_view(), name="upload-image"),
    path("diagnoses/", views.DiagnosisListView.as_view(), name="diagnosis-list"),
    path("diagnoses/new/", views.DiagnosisCreateView.as_view(), name="diagnosis-create"),
    path("diagnoses/<uuid:pk>/", views.DiagnosisDetailView.as_view(), name="diagnosis-detail"),
    path("diagnoses/<uuid:pk>/image/", views.diagnosis_image, name="diagnosis-image"),
    # Public knowledge base
    path("diseases/", views.DiseaseListView.as_view(), name="disease-list"),
    path("diseases/<slug:label>/", views.DiseaseDetailView.as_view(), name="disease-detail"),
]
