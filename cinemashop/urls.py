from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('pages.urls')),
    path('accounts/', include('accounts.urls')),
    path('accounts/', include('django.contrib.auth.urls')),
    path('movies/', include('movies.urls')),
    path('booking/', include('booking.urls')),
    path('search/',include('search_app.urls')),
    path('vouchers/',include('vouchers.urls'))

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
