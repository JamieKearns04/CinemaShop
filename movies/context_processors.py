from movies.models import Showing, Review
from django.db.models import Avg

# Gathers the showings for a particular movie on a given day.
def get_monday_showings(request):
    movie_id = request.resolver_match.kwargs.get('pk')
    showings = Showing.objects.filter(day="Monday", movie_id=movie_id)
    return {'monday_showings':showings}

def get_tuesday_showings(request):
    movie_id = request.resolver_match.kwargs.get('pk')
    showings = Showing.objects.filter(day="Tuesday", movie_id=movie_id)
    return {'tuesday_showings':showings}

def get_wednesday_showings(request):
    movie_id = request.resolver_match.kwargs.get('pk')
    showings = Showing.objects.filter(day="Wednesday", movie_id=movie_id)
    return {'wednesday_showings':showings}

def get_thursday_showings(request):
    movie_id = request.resolver_match.kwargs.get('pk')
    showings = Showing.objects.filter(day="Thursday", movie_id=movie_id)
    return {'thursday_showings':showings}

def get_friday_showings(request):
    movie_id = request.resolver_match.kwargs.get('pk')
    showings = Showing.objects.filter(day="Friday", movie_id=movie_id)
    return {'friday_showings':showings}

def get_saturday_showings(request):
    movie_id = request.resolver_match.kwargs.get('pk')
    showings = Showing.objects.filter(day="Saturday", movie_id=movie_id)
    return {'saturday_showings':showings}

def get_sunday_showings(request):
    movie_id = request.resolver_match.kwargs.get('pk')
    showings = Showing.objects.filter(day="Sunday", movie_id=movie_id)
    return {'sunday_showings':showings}


def average_review_rating(request):
    movie_id = request.resolver_match.kwargs.get('pk')
    reviews = Review.objects.filter(movie_id=movie_id)
    average_rating = reviews.aggregate(Avg('rating'))['rating__avg']

    if average_rating is None:
        average_rating = 0.0

    return {'average_rating': average_rating}
