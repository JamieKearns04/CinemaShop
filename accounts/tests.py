from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import CustomUser, Profile
from django.urls import reverse

# Create your tests here.

class CustomUserTestCase(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username = 'unitestuser',
            email = 'unitestuser@gmail.com',
            password = 'unitestpassword',
            age = 25,
            date_of_birth = '2000-01-01'
        )
        self.profile = Profile.objects.create(user=self.user, email=self.user.email)
    
    def test_create_user(self):
        self.assertEqual(self.user.username, 'unitestuser')
        self.assertEqual(self.user.email, 'unitestuser@gmail.com')
        self.assertEqual(self.user.age, 25)
        self.assertTrue(self.user.check_password('unitestpassword'))
    
    def test_account_profile_page_url(self):
        self.client.login(username='unitestuser', password='unitestpassword')
        url = reverse('accounts:show_profile', kwargs={'pk': self.profile.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
    def test_account_edit_page_url(self):
        self.client.login(username='unitestuser', password='unitestpassword')
        url = reverse('accounts:edit_profile', kwargs={'pk': self.profile.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
    def test_signup_page_url(self):
        self.client.login(username='unitestuser', password='unitestpassword')
        url = reverse('accounts:signup')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)