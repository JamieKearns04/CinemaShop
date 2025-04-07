from django.urls import path
from . import views

urlpatterns = [
    path('showing/<int:showing_id>/', views.booking_seat_selection, name='seat_selection'),
    path('book/', views.process_booking, name='process_booking'),
    path('success/', views.booking_success, name='booking_success'),
    path('cancel/', views.booking_cancel, name='booking_cancel'),
    path('order-history/', views.order_history, name='order_history'),
    path('order-details/<int:booking_id>/', views.order_details, name='order_details'),
]
