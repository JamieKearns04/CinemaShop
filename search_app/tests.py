from django.test import TestCase
from django.urls import reverse
from movies.models import Movie

class SearchViewTests(TestCase):

    def setUp(self):
        self.movie = Movie.objects.create(
            title="Harry Potter and the Half Blood Prince",
            description="A magical movie",
            publisher="Warner Bros",
            adult_price=15.00,
            child_price=10.00,
            available=True,
        )

    def test_search_view_status_code(self):
        response = self.client.get(reverse('search_app:searchResult'))
        self.assertEqual(response.status_code, 200)

    def test_search_view_template_used(self):
        response = self.client.get(reverse('search_app:searchResult'))
        self.assertTemplateUsed(response, 'search.html')

    def test_search_url_resolves(self):
        url = reverse('search_app:searchResult')  
        self.assertEqual(url, '/search/')  

    def test_search_view_context_data(self):
        response = self.client.get(reverse('search_app:searchResult') + '?q=Harry')
        self.assertEqual(response.status_code, 200)
        self.assertIn('movie_list', response.context)
        self.assertEqual(len(response.context['movie_list']), 1)  

    def test_filter_by_title(self):
        response = self.client.get(reverse('search_app:searchResult') + '?title=Harry')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['movie_list']), 1)  

    def test_filter_by_publisher(self):
        response = self.client.get(reverse('search_app:searchResult') + '?publisher=Warner Bros')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['movie_list']), 1)  

    def test_filter_by_min_price(self):
        response = self.client.get(reverse('search_app:searchResult') + '?min_price=12')
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(response.context['movie_list'][0].adult_price, 12)  

    def test_filter_by_max_price(self):
        response = self.client.get(reverse('search_app:searchResult') + '?max_price=15')
        self.assertEqual(response.status_code, 200)
        self.assertLessEqual(response.context['movie_list'][0].adult_price, 15)