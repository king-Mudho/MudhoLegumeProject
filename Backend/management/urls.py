from django.urls import path, include, re_path
from .views import *

urlpatterns = [
    path('upload/image/', image_upload),
    path('register/', UserRegistrationView.as_view(), name='register'),
    
]
