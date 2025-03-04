from django.db.models.signals import post_save
from django.dispatch import receiver
from booking.models import CinemaRoom, Seat

@receiver(post_save, sender=CinemaRoom)
def create_seats(sender, instance, created, **kwargs):
    if created:
        seats_per_row = 10  # Adjust based on your cinema layout
        num_rows = (instance.capacity // seats_per_row) + 1
        
        for row in range(1, num_rows + 1):
            for seat_num in range(1, seats_per_row + 1):
                if (row - 1) * seats_per_row + seat_num > instance.capacity:
                    break  # Stop if we've reached the room's capacity
                seat_number = f"{chr(64 + row)}{seat_num}"  # A1, A2, ..., Z10
                Seat.objects.create(cinema_room=instance, seat_number=seat_number)
        
        print(f"Created {instance.capacity} seats for {instance.name}.")