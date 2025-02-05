import uuid
from django.db import models
from django.urls import reverse

# Create your models here.
class Showing(models.Model):
    time = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.name

class Movie(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    publisher = models.CharField(max_length=200)

    adult_price = models.DecimalField(max_digits=6, decimal_places=2)
    child_price = models.DecimalField(max_digits=6, decimal_places=2)

    cover = models.ImageField(upload_to='covers/', blank=True)
    available = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True, blank = True, null= True)
    updated = models.DateTimeField(auto_now=True, blank = True, null= True)

    # Foerign Key for which showing of the movie eg. 12pm, 3pm etc.
    movie_showing = models.ForeignKey(Showing, 
        blank=True, 
        null=True, 
        on_delete=models.CASCADE
    )
    class Meta:
        ordering = ('title',)
        verbose_name = 'movie'
        verbose_name_plural = 'movies'
    
    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('console_detail', args=[str(self.id)])





