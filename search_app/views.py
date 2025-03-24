from django.views.generic import ListView
from django.db.models import Q
from movies.models import Movie

class SearchResultsListView(ListView):
    model = Movie
    context_object_name = 'movie_list'
    template_name = 'search.html'

    def get_queryset(self):
        query = Q()
        
        search_query = self.request.GET.get('q', '')
        title = self.request.GET.get('title', '')
        publisher = self.request.GET.get('publisher', '')
        min_price = self.request.GET.get('min_price', '')
        max_price = self.request.GET.get('max_price', '')

        if search_query:
            query &= Q(title__icontains=search_query)

        if title:
            query &= Q(title__icontains=title)

        if publisher:
            query &= Q(publisher__icontains=publisher)

        if min_price: 
                query &= Q(adult_price__gte=min_price) | Q(child_price__gte=min_price)

        if max_price: 
                query &= Q(adult_price__lte=max_price) | Q(child_price__lte=max_price)

        return Movie.objects.filter(query)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        context['title'] = self.request.GET.get('title', '')
        context['publisher'] = self.request.GET.get('publisher', '')
        context['min_price'] = self.request.GET.get('min_price', '')
        context['max_price'] = self.request.GET.get('max_price', '')
        return context
