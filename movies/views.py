from django.shortcuts import redirect, render, get_object_or_404
from django.views.generic import ListView, DetailView
from .models import Movie, Showing
from django.db.models import Q
from django.shortcuts import redirect, render, get_object_or_404


class MovieListView(ListView):
    model = Movie
    context_object_name = 'movie_list'
    template_name = 'movies/movie_list.html'


class MovieDetailView(DetailView):
    model = Movie
    template_name = 'movies/movie_detail.html'
    context_object_name = 'movie'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['movie_id'] = self.object.id
        return context


class ShowingDetailView(DetailView):
    model = Showing
    template_name = 'movies/movie_showing.html'
    context_object_name = 'showing'
