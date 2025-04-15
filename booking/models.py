
from django.db import models
from django.contrib.auth import get_user_model
import uuid
from django.core.validators import MinValueValidator, MaxValueValidator
from vouchers.models import Voucher

# Create your models here.

class CinemaRoom(models.Model):
    name = models.CharField(max_length=50)
    capacity = models.PositiveIntegerField()
    
    def __str__(self):
        return f"{self.name} ({self.capacity} seats)"
    
class Seat(models.Model):
    cinema_room = models.ForeignKey(CinemaRoom,on_delete=models.CASCADE)
    seat_number = models.CharField(max_length=10)
    is_booked = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['cinema_room', 'seat_number']
        
    def __str__(self):
        return f"{self.cinema_room.name} - Seat {self.seat_number}"
    
class Booking(models.Model):
    STATUS_CHOICES = {
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('canceled', 'Canceled')
    }
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    showing = models.ForeignKey('movies.Showing', on_delete=models.CASCADE)
    stripe_payment_id = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default = 'pending')
    created_at = models.DateTimeField(auto_now_add=True)
    voucher = models.ForeignKey(Voucher, 
                                related_name='bookings', 
                                null=True, 
                                blank=True, 
                                on_delete=models.SET_NULL)
    discount = models.IntegerField(default=0, 
                                validators=[MinValueValidator(0), 
                                MaxValueValidator(100)])


def qr_code_upload_path(instance, filename):
    return f'tickets/qr_codes/{uuid.uuid4()}.png'
    
class Ticket(models.Model):
    TICKET_TYPE = {
        ('adult', 'Adult'),
        ('child', 'Child')
    }
    
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    seat = models.ForeignKey(Seat, on_delete=models.CASCADE)
    ticket_type = models.CharField(max_length=10, choices = TICKET_TYPE)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    qr_code = models.ImageField(upload_to=qr_code_upload_path, blank=True)