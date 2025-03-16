from django.urls import path, include
from .views import (
    MovieListView, MovieDetailView, ShowingDetailView,
    add_review
)
from django.conf import settings

urlpatterns = [
    path('', MovieListView.as_view(), name='movie_list'),
    path('newreview/<uuid:pk>', add_review, name='add_review'),
    path('<uuid:pk>/', MovieDetailView.as_view(), name='movie_detail'),
    path('<uuid:movie_pk>/showing/<int:pk>', ShowingDetailView.as_view(), name='movie_showing')

]