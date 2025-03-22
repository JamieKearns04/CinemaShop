from django.views.generic import ListView
from django.db.models import Q
from movies.models import Movie

class SearchResultsListView(ListView):
    model = Movie
    context_object_name = 'movie_list'
    template_name = 'search.html'

    def get_queryset(self):
        query = self.request.GET.get('q','')  
        return Movie.objects.filter(Q(title__icontains=query) | Q(publisher__icontains=query) )

    def get_context_data(self, **kwargs):
        context = super(SearchResultsListView, self).get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q') 
        return context


# Create your views here.
