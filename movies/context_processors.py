from movies.models import Movie, Showing, Review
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


def get_movie_thumbnails(request):
    movies = Movie.objects.filter(on_display=True)
    return {'movies': movies}
    
