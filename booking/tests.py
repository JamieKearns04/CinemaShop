from django.test import TestCase
from django.contrib.auth import get_user_model
from booking.models import CinemaRoom, Seat, Booking, Ticket
from movies.models import Movie, Showing
from django.core.files.uploadedfile import SimpleUploadedFile
from io import BytesIO
import qrcode
from datetime import datetime

User = get_user_model()

# Create your tests here.
#cinema room
class CinemaRoomSignalTest(TestCase):
    def setUp(self):
        self.cinema_room = CinemaRoom.objects.create(name="Test Room", capacity=50)
        
    def test_cinema_room_creation(self):
        self.assertEqual(self.cinema_room.name, "Test Room")
        self.assertEqual(self.cinema_room.capacity, 50)


#seat creation
class SeatModelTest(TestCase):
    def setUp(self):
        self.cinema_room = CinemaRoom.objects.create(name="Room 1", capacity=10)

    def test_seat_creation_via_signal(self):
        self.assertEqual(Seat.objects.filter(cinema_room=self.cinema_room).count(), 10)


#booking
class BookingModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass")
        self.cinema_room = CinemaRoom.objects.create(name="Room 1", capacity=100)
        self.movie = Movie.objects.create(
            title="Test Movie",
            description="A test movie description.",
            publisher="Test Publisher",
            adult_price=10.00,
            child_price=5.00,
        )
        self.showing = Showing.objects.create(
            time_string="03:00",
            time = '2025-05-01 15:00:00',
            cinema_room=self.cinema_room,
            movie=self.movie,
        )
        self.booking = Booking.objects.create(
            user=self.user,
            showing=self.showing,
            stripe_payment_id="test_payment_id",
            status="pending",
        )

    def test_booking_creation(self):
        self.assertEqual(self.booking.user.username, "testuser")
        self.assertEqual(self.booking.showing.movie.title, "Test Movie")
        self.assertEqual(self.booking.status, "pending")
        self.assertEqual(self.booking.stripe_payment_id, "test_payment_id")

#ticket creation
class TicketModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass")
        self.cinema_room = CinemaRoom.objects.create(name="Room 1", capacity=100)
        self.movie = Movie.objects.create(
            title="Test Movie",
            description="A test movie description.",
            publisher="Test Publisher",
            adult_price=10.00,
            child_price=5.00,
        )
        self.showing = Showing.objects.create(
            time_string="03:00",
            time = '2025-05-01 15:00:00',
            cinema_room=self.cinema_room,
            movie=self.movie,
        )
        self.booking = Booking.objects.create(
            user=self.user,
            showing=self.showing,
            stripe_payment_id="test_payment_id",
            status="pending",
        )
        self.seat = Seat.objects.filter(cinema_room=self.cinema_room).first()

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        time_str = self.showing.time
        time_obj = datetime.strptime(time_str, '%Y-%m-%d %H:%M:%S')
        qr_data = f"""MOVIE: {self.showing.movie.title}
SEAT: {self.seat.seat_number}
SCREEN: {self.showing.cinema_room.name}
TIME: {time_obj.strftime('%d %b %Y %H:%M')}"""
        qr.add_data(qr_data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format="PNG")

        self.ticket = Ticket.objects.create(
            booking=self.booking,
            seat=self.seat,
            ticket_type="adult",
            price=10.00,
            qr_code=SimpleUploadedFile("qr_code.png", buffer.getvalue()),
        )

    def test_ticket_creation(self):
        self.assertEqual(self.ticket.booking.user.username, "testuser")
        self.assertEqual(self.ticket.seat.cinema_room, self.cinema_room)
        self.assertEqual(self.ticket.ticket_type, "adult")
        self.assertEqual(self.ticket.price, 10.00)
        self.assertTrue(self.ticket.qr_code)