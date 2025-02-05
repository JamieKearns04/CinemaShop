from django.shortcuts import redirect, render, get_object_or_404
from django.views.generic import ListView, DetailView
from .models import Console, Generation
from django.db.models import Q
from django.shortcuts import redirect, render, get_object_or_404


class ConsoleListView(ListView):
    model = Movie
    context_object_name = 'movie_list'
    template_name = 'movies/movie_list.html'
