from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Movie, Showing, Review
from booking.models import CinemaRoom
from accounts.models import Profile

# Create your tests here.
class MovieModelTest(TestCase):
    def setUp(self):
        self.cinema_room = CinemaRoom.objects.create(name="Room 1", capacity=100)
        self.movie = Movie.objects.create(
            title = 'Harry Potter and the Half Blood Prince',
            description = 'Test Description',
            publisher = 'Warner Bros',
            adult_price = 15.00,
            child_price = 10.00,
            available = True,
        )

        self.showing = Showing.objects.create(
            time_string = '12:00',
            time = '2025-05-01 15:00:00',
            cinema_room = self.cinema_room,
            movie = self.movie,
        )

    def test_movie_creation(self):
        self.assertEqual(self.movie.title, 'Harry Potter and the Half Blood Prince')
        self.assertEqual(self.movie.description, 'Test Description')
        self.assertEqual(self.movie.publisher, 'Warner Bros')
        self.assertEqual(self.movie.adult_price, 15.00)
        self.assertEqual(self.movie.child_price, 10.00)
        self.assertTrue(self.movie.available)

    def test_movie_str_method(self):
        self.assertEqual(str(self.movie), 'Harry Potter and the Half Blood Prince')

    def test_movie_get_absolute_url(self):
        expected_url = reverse('movie_detail', args=[str(self.movie.id)])
        self.assertEqual(self.movie.get_absolute_url(), expected_url)


class ShowingModelTest(TestCase):
    def setUp(self):
        self.cinema_room = CinemaRoom.objects.create(name="Room 1", capacity=100)
        self.movie = Movie.objects.create(
            title = 'Harry Potter and the Half Blood Prince',
            description = 'Test Description',
            publisher = 'Warner Bros',
            adult_price = 15.00,
            child_price = 10.00,
            available = True,
        )

        self.showing = Showing.objects.create(
            time_string = '12:00',
            time = '2025-05-01 15:00:00',
            cinema_room = self.cinema_room,
            movie = self.movie
        )

    def test_showing_creation(self):
        self.assertEqual(self.showing.time_string, '12:00')
        self.assertEqual(self.showing.time, '2025-05-01 15:00:00')


    def test_showing_str_method(self):
        self.assertEqual(str(self.showing), '12:00')


class ReviewsModelTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username = 'unitestuser',
            email = 'unitestuser@gmail.com',
            password = 'unitestpassword',
            age = 25,
            date_of_birth = '2000-01-01'
        )
        self.profile = Profile.objects.create(user=self.user, email=self.user.email)
        self.movie = Movie.objects.create(
            title = 'Harry Potter and the Half Blood Prince',
            description = 'Test Description',
            publisher = 'Warner Bros',
            adult_price = 15.00,
            child_price = 10.00,
            available = True,
        )
        self.review = Review.objects.create(
            movie = self.movie,
            title = "Test Review",
            review = "This is a test review",
            author = self.user
        )
        
    def test_review_creation(self):
        self.assertEqual(self.review.title, 'Test Review')
        self.assertEqual(self.review.review, 'This is a test review')


    def test_showing_str_method(self):
        self.assertEqual(str(self.review), 'Test Review')
    


class MoviesViewsTest(TestCase):
    def setUp(self):
        self.cinema_room = CinemaRoom.objects.create(name="Room 1", capacity=100)
        self.movie = Movie.objects.create(
            title = 'Test Movie',
            description = 'Test Description',
            publisher = 'Test Publisher',
            adult_price = 15.00,
            child_price = 10.00,
            available = True,
        )

        self.showing = Showing.objects.create(
            time_string = '12:00',
            time = '2025-05-01 15:00:00',
            cinema_room = self.cinema_room,
            movie = self.movie,
        )


    def test_movie_list_view(self):
        response = self.client.get(reverse('movie_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Movie') #Possibly remove this
        self.assertTemplateUsed(response, 'movies/movie_list.html')

    def test_movie_detail_view(self):
        response = self.client.get(reverse('movie_detail', args=[self.movie.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Movie')
        self.assertTemplateUsed(response, 'movies/movie_detail.html')

    def test_movie_showing_view(self):
        response = self.client.get(reverse('movie_showing', args=[self.movie.id, self.showing.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Movie')
        self.assertTemplateUsed(response, 'movies/movie_showing.html')


class AddReviewViewTestCase(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username = 'unitestuser',
            email = 'unitestuser@gmail.com',
            password = 'unitestpassword',
            age = 25,
            date_of_birth = '2000-01-01'
        )
        self.profile = Profile.objects.create(user=self.user, email=self.user.email)
        self.movie = Movie.objects.create(
            title = 'Harry Potter and the Half Blood Prince',
            description = 'Test Description',
            publisher = 'Warner Bros',
            adult_price = 15.00,
            child_price = 10.00,
            available = True,
        )
        # Gets the reverse of 'add_review'
        self.url = reverse('add_review', kwargs={'pk': self.movie.pk})

    def test_get_request(self):
        self.client.login(username='unitestuser', password='unitestpassword')
        response = self.client.get(reverse('add_review', kwargs={'pk': self.movie.pk}))
        
        self.assertTemplateUsed(response, 'movies/review_new.html')
        self.assertIn('movie', response.context)
        self.assertIn('form', response.context)
        self.assertEqual(response.context['movie'], self.movie)
    

    def test_post_request_with_valid_data(self):
        self.client.login(username='unitestuser', password='unitestpassword')
        valid_data = {
            'title': 'Great Movie!',
            'review': 'I really enjoyed the movie.'
        }
        
        response = self.client.post(reverse('add_review', kwargs={'pk': self.movie.pk}), valid_data)
        
        self.assertEqual(Review.objects.count(), 1)
        review = Review.objects.first()
        self.assertEqual(review.title, 'Great Movie!')
        self.assertEqual(review.review, 'I really enjoyed the movie.')
        self.assertEqual(review.author, self.user)
        
        self.assertRedirects(response, reverse('movie_list'))

    def test_logged_out_user_redirect(self):
        response = self.client.post(reverse('add_review', kwargs={'pk': self.movie.pk}), 
        {
            'title': 'Great Movie!',
            'review': 'Amazing review.'
        })
        self.assertRedirects(response, '/accounts/login/?next=/movies/newreview/{}'.format(self.movie.pk))

class ConsolesUrlsTestCase(TestCase):
    def setUp(self):
        self.cinema_room = CinemaRoom.objects.create(name="Room 1", capacity=100)
        self.movie = Movie.objects.create(
            title = 'Test Movie',
            description = 'Test Description',
            publisher = 'Test Publisher',
            adult_price = 15.00,
            child_price = 10.00,
            available = True,
        )

        self.showing = Showing.objects.create(
            time_string = '12:00',
            time = '2025-05-01 15:00:00',
            cinema_room = self.cinema_room,
            movie = self.movie,
        )

    def test_all_movies_url(self):
        url = reverse('movie_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_movie_detail_url(self):
        url = reverse('movie_detail', args=[str(self.movie.id)])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_movie_showing_url(self):
        url = reverse('movie_showing', args=[self.movie.id, self.showing.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)