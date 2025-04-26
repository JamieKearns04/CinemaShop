from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from .models import CustomUser, Profile, Movie
from django.urls import reverse
from movies.models import Showing
from booking.models import CinemaRoom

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
        
    def test_signup_view_creates_user(self):
        data = {
            'username': 'newuser',
            'email': 'new@test.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
            'age': 20,
            'date_of_birth': '2003-01-01'
        }
        
        response = self.client.post(reverse('accounts:signup'), data)

        user = get_user_model().objects.get(username='newuser')
        self.assertEqual(user.email, 'new@test.com')
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertTrue(user.groups.filter(name='Customer').exists())
        self.assertRedirects(response, reverse('accounts:edit_profile', kwargs={'pk': user.pk}))
            
class ManagerViewsTestCase(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.manager = User.objects.create_user(
            username='manager',
            password='managerpass123'
        )
        manager_group = Group.objects.create(name='Manager')
        self.manager.groups.add(manager_group)

        self.room = CinemaRoom.objects.create(
            name='Screen 1',
            capacity=40
        )

        self.movie = Movie.objects.create(
            title='Test Movie',
            description='Test Description',
            director='Test Director',
            publisher='Test Studio',
            adult_price=10.00,
            child_price=5.00,
            available=True
        )

        self.showing = Showing.objects.create(
            movie=self.movie,
            cinema_room=self.room,
            time='2025-01-01 12:00:00',
            time_string="12:00",
            day="Monday"
        )

    def test_manager_dashboard_access(self):
        self.client.login(username='manager', password='managerpass123')
        res = self.client.get(reverse('accounts:manager_dashboard'))
        self.assertEqual(res.status_code, 200)

        #unauth access
        self.client.login(username='testuser', password='testpass123')
        res = self.client.get(reverse('accounts:manager_dashboard'))
        self.assertEqual(res.status_code, 302)

    def test_movie_creation(self):
        self.client.login(username='manager', password='managerpass123')
        data = {
            'create_movie': '1',
            'title': 'New Movie',
            'description': 'New Description',
            'director': 'New Director',
            'publisher': 'New Studio',
            'adult_price': '12.00',
            'child_price': '6.00',
            'available': 'on'
        }
        res = self.client.post(reverse('accounts:manager_dashboard'), data)
        self.assertEqual(res.status_code, 302)
        self.assertTrue(Movie.objects.filter(title='New Movie').exists())

    def test_movie_deletion(self):
        self.client.login(username='manager', password='managerpass123')
        data = {
            'delete_movie': '1',
            'movie_id': self.movie.id
        }
        res = self.client.post(reverse('accounts:manager_dashboard'), data)
        self.assertEqual(res.status_code, 302)
        self.assertEqual(Movie.objects.count(), 0)

    def test_showing_creation(self):
        self.client.login(username='manager', password='managerpass123')
        data = {
            'create_showing': '1',
            'movie': self.movie.id,
            'cinema_room': self.room.id,
            'time': '2025-01-02 14:00:00',
            'time_string': '14:00',
            'day': 'Tuesday'
        }
        res = self.client.post(reverse('accounts:manager_dashboard'), data)
        self.assertEqual(res.status_code, 302)
        self.assertEqual(Showing.objects.count(), 2)

    def test_showing_deletion(self):
        self.client.login(username='manager', password='managerpass123')
        data = {
            'delete_showing': '1',
            'showing_id': self.showing.id
        }
        res = self.client.post(reverse('accounts:manager_dashboard'), data)
        self.assertEqual(res.status_code, 302)
        self.assertEqual(Showing.objects.count(), 0)

    def test_dashboard_context(self):
        self.client.login(username='manager', password='managerpass123')
        res = self.client.get(reverse('accounts:manager_dashboard'))

        self.assertIn('movie_form', res.context)
        self.assertIn('showing_form', res.context)

        self.assertIn('movies', res.context)
        self.assertIn('showings', res.context)

        self.assertEqual(res.context['movies'].count(), 1)
        self.assertEqual(res.context['showings'].count(), 1)