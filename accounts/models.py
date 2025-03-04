from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth import get_user_model
from django.urls import reverse
import uuid
import os
# from consoles.models import Console

# Create your models here.

class CustomUser(AbstractUser):
    age = models.PositiveBigIntegerField(null=True, blank = True)
    date_of_birth = models.DateField(blank=True, null=True)
    
    
class Profile(models.Model):
    user = models.OneToOneField(
        get_user_model(),
        null=True,
        on_delete=models.CASCADE,
    )
    email = models.CharField(max_length=255, null=True, blank=False)
    #fav_movie = models.ForeignKey(Movie, null=True, blank=True,on_delete=models.SET_NULL)
    f_name = models.CharField(max_length=255, null=True, blank=True)
    l_name = models.CharField(max_length=255, null=True, blank=True)
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
        ('N', 'Not Specified')
    ]
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES,default='N')
    
    
    def __str__(self):
        return str(self.user)
    
    def get_absolute_url(self):
        return reverse("accounts:show_profile", args={str(self.id)})
    