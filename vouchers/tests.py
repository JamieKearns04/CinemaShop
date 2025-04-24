from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from movies.models import Showing, Movie
from .models import Voucher
from django.contrib.messages import get_messages
from .forms import VoucherApplyForm
from booking.models import CinemaRoom
class VoucherModelTest(TestCase):

    def setUp(self):
        now = timezone.now()
        self.valid_voucher = Voucher.objects.create(
            code="SPRING50",
            valid_from=now - timedelta(days=1),
            valid_to=now + timedelta(days=1),
            discount=50,
            active=True
        )
        self.inactive_voucher = Voucher.objects.create(
            code="OFFLINE30",
            valid_from=now - timedelta(days=2),
            valid_to=now + timedelta(days=2),
            discount=30,
            active=False
        )
        self.expired_voucher = Voucher.objects.create(
            code="OLD10",
            valid_from=now - timedelta(days=10),
            valid_to=now - timedelta(days=1),
            discount=10,
            active=True
        )
        
       

    def test_voucher_str_returns_code(self):
        self.assertEqual(str(self.valid_voucher), "SPRING50")

    def test_valid_voucher_active_and_in_date_range(self):
        now = timezone.now()
        self.assertTrue(self.valid_voucher.active)
        self.assertLessEqual(self.valid_voucher.valid_from, now)
        self.assertGreaterEqual(self.valid_voucher.valid_to, now)

    def test_inactive_voucher_is_not_active(self):
        self.assertFalse(self.inactive_voucher.active)

    def test_expired_voucher_out_of_date_range(self):
        now = timezone.now()
        self.assertLess(self.expired_voucher.valid_to, now)

    def test_discount_within_valid_range(self):
        self.assertGreaterEqual(self.valid_voucher.discount, 0)
        self.assertLessEqual(self.valid_voucher.discount, 100)


class VoucherApplyViewTests(TestCase):
    def setUp(self):
        now = timezone.now()

        self.cinema_room = CinemaRoom.objects.create(name="Room 1", capacity=100)

     
        self.movie = Movie.objects.create(
            title = 'Harry Potter and the Half Blood Prince',
            description = 'Test Description',
            publisher = 'Warner Bros',
            adult_price = 15.00,
            child_price = 10.00,
            available = True,
        )
        self.showing = Showing.objects.create(
            time_string = '12:00',
            time = '2025-05-01 15:00:00',
            cinema_room = self.cinema_room,
            movie = self.movie,
        )

     
        self.valid_voucher = Voucher.objects.create(
            code="SPRING50",
            valid_from=now - timedelta(days=1),
            valid_to=now + timedelta(days=1),
            discount=50,
            active=True
        )

        self.invalid_voucher_code = "INVALIDCODE"

    def test_voucher_application_valid_form(self):
        response = self.client.post(reverse('vouchers:apply'), {'code': self.valid_voucher.code})
        self.assertEqual(response.status_code, 302) 
        self.assertEqual(self.client.session.get('voucher_id'), self.valid_voucher.id)  

    def test_voucher_application_invalid_code(self):
        response = self.client.post(reverse('vouchers:apply'), {'code': self.invalid_voucher_code})
        self.assertEqual(response.status_code, 302) 
        self.assertIsNone(self.client.session.get('voucher_id')) 

    def test_redirect_with_showing_id(self):
        session = self.client.session
        session['showing_id'] = self.showing.id 
        session.save()

        response = self.client.post(reverse('vouchers:apply'), {'code': self.valid_voucher.code})
        self.assertRedirects(response, reverse('seat_selection', kwargs={'showing_id': self.showing.id})) 

    def test_redirect_without_showing_id(self):
        response = self.client.post(reverse('vouchers:apply'), {'code': self.valid_voucher.code})
        self.assertRedirects(response, reverse('movie_list'))  

        messages = list(get_messages(response.wsgi_request))
        self.assertIn("Missing showing information. Please select a movie first.", [msg.message for msg in messages])