from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Movie, Showing, Review
from booking.models import CinemaRoom
from accounts.models import Profile
from .context_processors import (
    get_monday_showings,
    get_tuesday_showings,
    get_wednesday_showings,
    get_thursday_showings,
    get_friday_showings,
    get_saturday_showings,
    get_sunday_showings,
    get_movie_thumbnails
)
from unittest.mock import MagicMock

# Create your tests here.
class MovieModelTest(TestCase):
    def setUp(self):
        self.cinema_room = CinemaRoom.objects.create(name="Room 1", capacity=100)
        self.movie = Movie.objects.create(
            title = 'Harry Potter and the Half Blood Prince',
            description = 'Test Description',
            director= 'Test Director',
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

        self.user = get_user_model().objects.create_user(
            username = 'unitestuser',
            email = 'unitestuser@gmail.com',
            password = 'unitestpassword',
            age = 25,
            date_of_birth = '2000-01-01'
        )

    def test_movie_creation(self):
        self.assertEqual(self.movie.title, 'Harry Potter and the Half Blood Prince')
        self.assertEqual(self.movie.description, 'Test Description')
        self.assertEqual(self.movie.director, 'Test Director')
        self.assertEqual(self.movie.publisher, 'Warner Bros')
        self.assertEqual(self.movie.adult_price, 15.00)
        self.assertEqual(self.movie.child_price, 10.00)
        self.assertTrue(self.movie.available)


    def test_movie_str_method(self):
        self.assertEqual(str(self.movie), 'Harry Potter and the Half Blood Prince')


    def test_movie_get_absolute_url(self):
        expected_url = reverse('movie_detail', args=[str(self.movie.id)])
        self.assertEqual(self.movie.get_absolute_url(), expected_url)


    def test_average_rating_with_reviews(self):
        Review.objects.create(movie=self.movie, rating=4.0, author=self.user)
        Review.objects.create(movie=self.movie, rating=3.5, author=self.user)
        Review.objects.create(movie=self.movie, rating=5.0, author=self.user)

        average = self.movie.average_rating()
        self.assertEqual(average, 4.2) # (4.0 + 3.5 + 5.0) / 3 = 4.16667 which gets rounded to 4.2


    def test_average_rating_no_reviews(self):
        average = self.movie.average_rating()
        self.assertEqual(average, 0) # 0 should be returned as no reviews have been made 

    
    def test_average_rating_rounding(self):
        Review.objects.create(movie=self.movie, rating=3.333, author=self.user)
        Review.objects.create(movie=self.movie, rating=4.666, author=self.user)

        average = self.movie.average_rating()
        self.assertEqual(average, 4.0) # (3.333 + 4.666) / 2 = 4.0 after rounding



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

    def test_showing_get_absolute_url(self):
        expected_url = reverse('movie_showing', args=[str(self.movie.id), str(self.showing.id)])
        self.assertEqual(self.showing.get_absolute_url(), expected_url)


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
            rating = 4.5,
            author = self.user
        )
        
    def test_review_creation(self):
        self.assertEqual(self.review.title, 'Test Review')
        self.assertEqual(self.review.review, 'This is a test review')


    def test_review_str_method(self):
        self.assertEqual(str(self.review), 'This is a test review')


    def test_review_get_absolute_url(self):
        expected_url = reverse('movie_detail', args=[str(self.movie.id)])
        self.assertEqual(self.review.get_absolute_url(), expected_url)
    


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
            'review': 'I really enjoyed the movie.',
            'rating': 4.5
        }
        
        response = self.client.post(reverse('add_review', kwargs={'pk': self.movie.pk}), valid_data)
        
        self.assertEqual(Review.objects.count(), 1)
        review = Review.objects.first()
        self.assertEqual(review.title, 'Great Movie!')
        self.assertEqual(review.review, 'I really enjoyed the movie.')
        self.assertEqual(review.rating, 4.5)
        self.assertEqual(review.author, self.user)
        
        self.assertRedirects(response, reverse('movie_list'))

    def test_logged_out_user_redirect(self):
        response = self.client.post(reverse('add_review', kwargs={'pk': self.movie.pk}), 
        {
            'title': 'Great Movie!',
            'review': 'Amazing review.',
            'rating': 5
        })
        self.assertRedirects(response, '/accounts/login/?next=/movies/newreview/{}'.format(self.movie.pk))

class MoviesUrlsTestCase(TestCase):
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


# Context Proccessors Tests
class ContextProccessorsTestCase(TestCase):
    def setUp(self):
        self.cinema_room = CinemaRoom.objects.create(name="Room 1", capacity=100)
        self.movie = Movie.objects.create(
            title = 'Harry Potter and the Order of The Phoenix',
            description = 'He who must not be named has returned',
            publisher = 'Warner Bros',
            adult_price = 15.00,
            child_price = 10.00,
            available = True,
        )

        # Creating showing objects for each day
        self.showing_monday = Showing.objects.create(
            movie=self.movie, day = "Monday", time_string = "10:00", time = "2025-03-24 10:00:00", cinema_room = self.cinema_room
        )
        self.showing_tuesday = Showing.objects.create(
            movie=self.movie, day = "Tuesday", time_string = "10:00", time = "2025-03-24 10:00:00", cinema_room = self.cinema_room
        )
        self.showing_wednesday = Showing.objects.create(
            movie=self.movie, day = "Wednesday", time_string = "10:00", time = "2025-03-24 10:00:00", cinema_room = self.cinema_room
        )
        self.showing_thursday = Showing.objects.create(
            movie=self.movie, day = "Thursday", time_string = "10:00", time = "2025-03-24 10:00:00", cinema_room = self.cinema_room
        )
        self.showing_friday = Showing.objects.create(
            movie=self.movie, day = "Friday", time_string = "10:00", time = "2025-03-24 10:00:00", cinema_room = self.cinema_room
        )
        self.showing_saturday = Showing.objects.create(
            movie=self.movie, day = "Saturday", time_string = "10:00", time = "2025-03-24 10:00:00", cinema_room = self.cinema_room
        )
        self.showing_sunday = Showing.objects.create(
            movie=self.movie, day = "Sunday", time_string = "10:00", time = "2025-03-24 10:00:00", cinema_room = self.cinema_room
        )

    def test_get_monday_showings(self):
        # MagicMock simulates real objects in tests
        request = MagicMock()
        request.resolver_match.kwargs = {'pk': str(self.movie.id)}
        context = get_monday_showings(request)

        self.assertEqual(len(context['monday_showings']), 1)
        self.assertIn(self.showing_monday, context['monday_showings'])

    def test_get_tuesday_showings(self):
        request = MagicMock()
        request.resolver_match.kwargs = {'pk': str(self.movie.id)}
        context = get_tuesday_showings(request)
        
        self.assertEqual(len(context['tuesday_showings']), 1)
        self.assertIn(self.showing_tuesday, context['tuesday_showings'])

    def test_get_wednesday_showings(self):
        request = MagicMock()
        request.resolver_match.kwargs = {'pk': str(self.movie.id)}
        context = get_wednesday_showings(request)
        
        self.assertEqual(len(context['wednesday_showings']), 1)
        self.assertIn(self.showing_wednesday, context['wednesday_showings'])

    def test_get_thursday_showings(self):
        request = MagicMock()
        request.resolver_match.kwargs = {'pk': str(self.movie.id)}
        context = get_thursday_showings(request)
        
        self.assertEqual(len(context['thursday_showings']), 1)
        self.assertIn(self.showing_thursday, context['thursday_showings'])

    def test_get_friday_showings(self):
        request = MagicMock()
        request.resolver_match.kwargs = {'pk': str(self.movie.id)}
        context = get_friday_showings(request)
        
        self.assertEqual(len(context['friday_showings']), 1)
        self.assertIn(self.showing_friday, context['friday_showings'])

    def test_get_saturday_showings(self):
        request = MagicMock()
        request.resolver_match.kwargs = {'pk': str(self.movie.id)}
        context = get_saturday_showings(request)
        
        self.assertEqual(len(context['saturday_showings']), 1)
        self.assertIn(self.showing_saturday, context['saturday_showings'])

    def test_get_sunday_showings(self):
        request = MagicMock()
        request.resolver_match.kwargs = {'pk': str(self.movie.id)}
        context = get_sunday_showings(request)
        
        self.assertEqual(len(context['sunday_showings']), 1)
        self.assertIn(self.showing_sunday, context['sunday_showings'])

    def test_get_movie_thumbnails(self):
        # Creates a movie with the on_display attribute = True which means the movie is being advertised
        movie_on = Movie.objects.create(
            title = 'On Display',
            description = 'This movie is being advertised',
            publisher = 'Test Publisher',
            adult_price = 15.00,
            child_price = 10.00,
            available = True,
            on_display=True,
        )

        # Creates a movie with the on_display attribute = False which means the movie is NOT being advertised
        movie_off = Movie.objects.create(
            title = 'Not On Display',
            description = 'This movie is NOT being advertised',
            publisher = 'Test Publisher',
            adult_price = 15.00,
            child_price = 10.00,
            available = True,
            on_display=False,
        )

        context = get_movie_thumbnails(request=None)

        self.assertIn(movie_on, context['movies'])
        self.assertNotIn(movie_off, context['movies'])
    
