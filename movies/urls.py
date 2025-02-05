from django.urls import path, include
from .views import (
    MovieListView
)
from django.conf import settings

urlpatterns = [
    path('', MovieListView.as_view(), name='movie_list'),
]