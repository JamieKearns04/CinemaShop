from django.test import TestCase
from django.urls import reverse
from .models import Movie, Showing

# Create your tests here.
class MovieeModelTest(TestCase):
    def setUp(self):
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
            screen_no = '2',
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
            screen_no = '2',
            movie = self.movie,
        )

    def test_showing_creation(self):
        self.assertEqual(self.showing.time_string, '12:00')
        self.assertEqual(self.showing.time, '2025-05-01 15:00:00')
        self.assertEqual(self.showing.screen_no, '2')


    def test_showing_str_method(self):
        self.assertEqual(str(self.showing), '12:00')


class MoviesViewsTest(TestCase):
    def setUp(self):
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
            screen_no = '2',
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


class ConsolesUrlsTestCase(TestCase):
    def setUp(self):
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
            screen_no = '2',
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