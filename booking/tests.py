from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from booking.models import CinemaRoom, Seat, Booking, Ticket
from movies.models import Movie, Showing
from accounts.models import Profile, CustomUser
from django.utils import timezone
from vouchers.models import Voucher
from django.core.files.uploadedfile import SimpleUploadedFile
from io import BytesIO
import qrcode
from datetime import datetime
import stripe
from decimal import Decimal
from django.urls import reverse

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

class BookingViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        Profile.objects.create(user=self.user)
        
        self.cinema_room = CinemaRoom.objects.create(
            name='Test Room',
            capacity=50
        )
        
        self.movie = Movie.objects.create(
            title='Test Movie',
            description='Test Description',
            publisher='Test Publisher',
            adult_price=10.00,
            child_price=5.00
        )
        
        self.showing = Showing.objects.create(
            time_string="15:00",
            time='2025-05-01 15:00:00',
            cinema_room=self.cinema_room,
            movie=self.movie
        )

        for i in range(1, 51):
            Seat.objects.create(
                cinema_room=self.cinema_room,
                seat_number=i,
                is_booked=False
            )
        
        self.voucher = Voucher.objects.create(
            code="TEST20",
            discount=20,
            active=True,
            valid_from=timezone.now(),
            valid_to=timezone.now() + timezone.timedelta(days=30))
        
        stripe.api_key = 'sk_test_4eC39HqLyjWDarjtT1zdp7dc'
    
    def check_seat_selection_access(self):
        res = self.client.get(reverse('seat_selection', args=[self.showing.id]))
        self.assertEqual(res.status_code, 200)

        self.client.login(username='testuser', password='testpass123')
        res = self.client.get(reverse('seat_selection', args=[self.showing.id]))
        self.assertEqual(res.status_code, 200)
        self.assertTemplateUsed(res, 'booking/seat_selection.html')
        return res
    
    def test_booking_seat_selection_view(self):
        res = self.check_seat_selection_access()
        
        session = self.client.session
        session['voucher_id'] = self.voucher.id
        session.save()
        res = self.client.get(reverse('seat_selection', args=[self.showing.id]))
        self.assertEqual(res.context['voucher'], self.voucher)
        self.assertEqual(res.context['discount'], 0.2)

    def test_process_booking_view(self):
        self.client.login(username='testuser', password='testpass123')
        
        session = self.client.session
        session['showing_id'] = self.showing.id
        session['voucher_id'] = self.voucher.id
        session.save()

        real_stripe = stripe.checkout.Session.create
        stripe.checkout.Session.create = lambda **kwargs: {
            'id': 'test_session_id',
            'url': 'http://test.url'
        }

        post_data = {
            'showing_id': self.showing.id,
            'seats': ['1', '2'],
            'ticket_type_1': 'adult',
            'ticket_type_2': 'child'
        }
        
        res = self.client.post(reverse('process_booking'), post_data)
        self.assertEqual(res.status_code, 302)

        book = Booking.objects.first()
        self.assertEqual(book.user.username, "testuser")
        self.assertEqual(book.showing.movie.title, "Test Movie")
        
        s1 = Seat.objects.get(id=1)
        s2 = Seat.objects.get(id=2)
        self.assertTrue(s1.is_booked)
        self.assertTrue(s2.is_booked)

        tix = Ticket.objects.filter(booking=book)
        self.assertEqual(tix.count(), 2)
        adult = tix.get(seat=s1)
        child = tix.get(seat=s2)
        self.assertEqual(adult.ticket_type, "adult")
        self.assertEqual(child.ticket_type, "child")

        stripe.checkout.Session.create = real_stripe

    def test_booking_success_view(self):
        self.client.login(username='testuser', password='testpass123')
        book = Booking.objects.create(
            user=self.user,
            showing=self.showing,
            stripe_payment_id="test_payment_id",
            status="success"
        )
        res = self.client.get(reverse('booking_success'))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.context['booking'], book)

    def test_booking_cancel_view(self):
        res = self.client.get(reverse('booking_cancel'))
        self.assertEqual(res.status_code, 200)

    def test_order_history_view(self):
        self.client.login(username='testuser', password='testpass123')
        Booking.objects.create(
            user=self.user,
            showing=self.showing,
            stripe_payment_id="test_payment_id1",
            status="success"
        )
        Booking.objects.create(
            user=self.user,
            showing=self.showing,
            stripe_payment_id="test_payment_id2",
            status="success"
        )
        
        res = self.client.get(reverse('order_history'))
        self.assertEqual(len(res.context['bookings']), 2)

    def test_order_details_view(self):
        self.client.login(username='testuser', password='testpass123')
        book = Booking.objects.create(
            user=self.user,
            showing=self.showing,
            stripe_payment_id="test_payment_id",
            status="success",
            voucher=self.voucher,
            discount=Decimal('3.00')
        )

        s1 = Seat.objects.filter(cinema_room=self.cinema_room).first()
        s2 = Seat.objects.filter(cinema_room=self.cinema_room).last()
        
        Ticket.objects.create(
            booking=book,
            seat=s1,
            ticket_type="adult",
            price=Decimal('10.00')
        )
        Ticket.objects.create(
            booking=book,
            seat=s2,
            ticket_type="child",
            price=Decimal('5.00')
        )
        
        res = self.client.get(reverse('order_details', args=[book.id]))
        self.assertEqual(res.context['total'], Decimal('15.00'))

        other = User.objects.create_user(username="otheruser", password="testpass")
        Profile.objects.create(user=other)
        self.client.login(username="otheruser", password="testpass")
        res = self.client.get(reverse('order_details', args=[book.id]))
        self.assertEqual(res.status_code, 404)
