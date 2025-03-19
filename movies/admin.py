from django.contrib import admin
from .models import Movie, Showing, Review

# Register your models here.
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "publisher", "adult_price", "child_price", )

admin.site.register(Movie, MovieAdmin)
admin.site.register(Showing)
admin.site.register(Review)