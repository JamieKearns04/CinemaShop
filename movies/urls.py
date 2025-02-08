from django.urls import path, include
from .views import (
    MovieListView, MovieDetailView
)
from django.conf import settings

urlpatterns = [
    path('', MovieListView.as_view(), name='movie_list'),
    path('<uuid:pk>/', MovieDetailView.as_view(), name='movie_detail'),

]