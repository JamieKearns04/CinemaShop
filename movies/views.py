from django.shortcuts import redirect, render, get_object_or_404
from django.views.generic import ListView, DetailView
from .models import Movie, Showing, Review
from .forms import ReviewForm
from django.db.models import Q
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth.decorators import login_required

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


@login_required
def add_review(request, pk):
    movie = get_object_or_404(Movie, pk=pk)

    if request.method == "POST":
        form = ReviewForm(request.POST)

        if form.is_valid():
            author = request.user
            title = form.cleaned_data['title']
            review_text = form.cleaned_data['review']
            rating = form.cleaned_data['rating']

            reviewObject = Review(
                movie=movie, 
                title=title,
                review=review_text,
                rating=rating,
                author=author
            )

            reviewObject.save()

            return redirect('movie_list')

    else:
        form = ReviewForm()

    context = {
        "movie": movie,
        "form": form
    }

    return render(request, 'movies/review_new.html', context)


class MovieListViewHomePage(ListView):
    model = Movie
    context_object_name = 'movie_slideshow'
    template_name = 'home.html'