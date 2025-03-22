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
        # Use 'search_app:searchResult' with the namespace
        response = self.client.get(reverse('search_app:searchResult'))
        self.assertEqual(response.status_code, 200)

    def test_search_view_template_used(self):
        response = self.client.get(reverse('search_app:searchResult'))
        self.assertTemplateUsed(response, 'search.html')

    def test_search_url_resolves(self):
        url = reverse('search_app:searchResult')  # Matches the namespace and name
        self.assertEqual(url, '/search/')  # Path should match the route in the main urls.py

    def test_search_view_context_data(self):
        response = self.client.get(reverse('search_app:searchResult') + '?q=Harry')
        self.assertEqual(response.status_code, 200)
        self.assertIn('movie_list', response.context)
        self.assertEqual(len(response.context['movie_list']), 1)  # Only one movie matches "Harry"