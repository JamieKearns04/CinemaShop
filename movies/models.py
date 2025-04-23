import uuid
from django.db import models
from django.urls import reverse
from django.conf import settings
from imagekit.models import ImageSpecField
from imagekit.processors import ResizeToFill

# Create your models here.
class Movie(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    director = models.CharField(max_length=200)
    publisher = models.CharField(max_length=200)
    image = models.ImageField(upload_to='movie_images', blank=True)
    thumbnail = models.ImageField(upload_to='movie_thumbnails', blank=True)
    on_display = models.BooleanField(default=False) # Used to filter if the movie is being displayed on the home page or not.
    adult_price = models.DecimalField(max_digits=6, decimal_places=2)
    child_price = models.DecimalField(max_digits=6, decimal_places=2)
    cover = ImageSpecField( 
        source='image', 
        processors=[ResizeToFill(250, 350)],
        format='png',
        options={'quality':60}
    )
    thumbnail_cover = ImageSpecField(
        source='thumbnail', 
        processors=[ResizeToFill(900, 525)],
        format='png',
        options={'quality':60}
    )

    available = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True, blank = True, null= True)
    updated = models.DateTimeField(auto_now=True, blank = True, null= True)
    
    class Meta:
        ordering = ('title',)
        verbose_name = 'movie'
        verbose_name_plural = 'movies'
    
    def __str__(self):
        return self.title

    def average_rating(self):
        reviews = self.reviews.all()
        
        if reviews:
            average = sum(review.rating for review in reviews) / reviews.count()
            return round(average, 1)

        return 0 # Returns 0 if there is no reviews

    def get_absolute_url(self):
        return reverse('movie_detail', args=[str(self.id)])


class Showing(models.Model):
    time_string = models.CharField(max_length=20, default="00:00")
    day = models.CharField(max_length=20, default="Not Set")
    time = models.DateTimeField(blank=True, null=True)
    cinema_room = models.ForeignKey('booking.CinemaRoom', on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, 
        related_name='showings',
        blank=True, 
        null=True, 
        on_delete=models.CASCADE
    )

    def __str__(self):
        return self.time_string

    def get_absolute_url(self):
        return reverse('movie_showing', args=[str(self.movie.id), str(self.id)])


class Review(models.Model):
    movie = models.ForeignKey(Movie, 
        related_name='reviews',
        blank=True, 
        null=True, 
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=50, blank=True)
    review = models.TextField(max_length=200, blank=True)
    rating = models.FloatField()
    created_date = models.DateField(auto_now_add=True)


    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE
    )

    def __str__(self):
        return self.review

    def get_absolute_url(self):
        return reverse('movie_detail', args=[str(self.movie.id)])

