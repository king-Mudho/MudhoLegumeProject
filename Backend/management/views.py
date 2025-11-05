from django.shortcuts import render
from rest_framework import permissions , viewsets , response , status , decorators , authentication
# Create your views here.
from django.http import HttpResponse, JsonResponse
from django.views.generic import View
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.views.decorators.csrf import csrf_exempt
from Backend.settings import BASE_DIR 
import random 
from .models import *
from .serialiser import *
from PIL import Image
import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import  load_model
import numpy as np
from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status

def load_and_resize_image(file_path, target_shape=(500, 500, 3)):
    # Open the image file
    image = Image.open(file_path)
    
    # Resize the image
    resized_image = image.resize((target_shape[1], target_shape[0]))
    
    # Convert to RGB if the image has an alpha channel
    if resized_image.mode == 'RGBA':
        resized_image = resized_image.convert('RGB')
    
    # Convert the image to numpy array
    image_array = np.array(resized_image)
    
    # Close the image
    image.close()
    
    return image_array

def pedict(img):
    # Load the model
    model = load_model(f"{BASE_DIR}/legumebeans.h5", compile=False)
    img_array = tf.keras.utils.img_to_array(img)
    img_array = tf.expand_dims(img_array, 0) # Create a batch

    predictions = model.predict(img_array)
    score = tf.nn.softmax(predictions[0]) #
    return ['Angular','been rust','healthy'][list(predictions[0]).index(1.0)] ,float(score[0])

@decorators.api_view(['POST'])
@csrf_exempt
def image_upload(request):
    # Access the uploaded image file
    image_file = request.FILES.get("image","")

    if image_file:
      # Save the image to storage (modify based on your storage choice)
      file_path = f'{BASE_DIR}/uploads/{random.random()}{image_file.name}'
      with open(file_path, 'wb+') as destination:
        for chunk in image_file.chunks():
          destination.write(chunk)

      image = load_and_resize_image(file_path)

      p , s = pedict(image)
      print(p,s)
      try :
        disease = Disease.objects.get(name__icontains=p)
        disease_serializer = DiseaseSerializer(disease).data
        
        pesticides = Pesticide.objects.filter(disease=disease)
        pesticides_serializer = PesticideSerializer(pesticides, many=True).data
        
        preventions = Prevention.objects.filter(disease=disease)
        prevention_serializer = PreventionSerializer(preventions, many=True).data
      except :
        prevention_serializer = pesticides_serializer = disease_serializer = None 
        
      print(disease_serializer)
      return JsonResponse({"p" :p , "s" :s ,"disease":disease_serializer , "pesticides": pesticides_serializer , "prevention" : prevention_serializer},status=200)
    else:
      return JsonResponse({'error': 'No image uploaded.'}, status=400)

class UserRegistrationView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({"message": "User created successfully.", "user_id": user.id}, status=status.HTTP_201_CREATED)
