from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import CustomUser, Profile
#from consoles.models import Console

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
        fields = ['gender','f_name','l_name'] #add 'fav_movie' when movies model built
        
        labels= {
            'f_name': 'First Name',
            'l_name': 'Last Name',
            'fav_movie': 'Favorite Movie',
            'gender': 'Gender',
        }