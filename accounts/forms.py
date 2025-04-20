from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import CustomUser, Profile
from movies.models import Movie, Showing

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'age','date_of_birth')

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = fields = ('username', 'email', 'age','date_of_birth')
        
class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['gender','f_name','l_name', 'fav_movie']
        
        labels= {
            'f_name': 'First Name',
            'l_name': 'Last Name',
            'fav_movie': 'Favorite Movie',
            'gender': 'Gender',
        }

class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = ['title', 'description', 'director', 'publisher', 'image', 'thumbnail', 'on_display', 'adult_price', 'child_price', 'available']

class ShowingForm(forms.ModelForm):
    class Meta:
        model = Showing
        fields = ['time_string', 'day', 'time', 'cinema_room', 'movie']