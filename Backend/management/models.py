from django.db import models

# Create your models here.
class Disease(models.Model):
    name = models.CharField(max_length=255)
    cause = models.TextField()
    cure = models.TextField()

    def __str__(self):
        return self.name

class Prevention(models.Model):
    name= models.CharField(max_length=255)
    disease = models.ForeignKey(Disease, related_name='preventions', on_delete=models.CASCADE)
    description = models.TextField()

    def __str__(self):
        return f"{self.name} Prevention for {self.disease.name}"

class Pesticide(models.Model):
    name= models.CharField(max_length=255)
    disease = models.ForeignKey(Disease, related_name='pesticides', on_delete=models.CASCADE)
    description = models.TextField()

    def __str__(self):
        return f"{self.name}  Pesticide for {self.disease.name}"