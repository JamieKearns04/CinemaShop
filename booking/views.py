from django.shortcuts import render, get_object_or_404, redirect
from movies.models import Showing, Movie
from booking.models import Seat, Booking, Ticket
from vouchers.models import Voucher
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.conf import settings
from django.core.files import File
from io import BytesIO
import uuid
import stripe
import qrcode
from decimal import Decimal

# Create your views here.

stripe.api_key = settings.STRIPE_SECRET_KEY

def booking_seat_selection(request, showing_id):
    request.session['showing_id'] = showing_id
    showing = get_object_or_404(Showing, id=showing_id)
    all_seats = Seat.objects.filter(cinema_room=showing.cinema_room)
    
    # Checking if a voucher has been applied or not
    voucher = None
    voucher_id = request.session.get('voucher_id')
    if voucher_id:
        try:
            voucher = Voucher.objects.get(id=voucher_id)

        except Voucher.DoesNotExist:
            voucher = None

    discount = 0 
    if voucher:
        discount = voucher.discount / 100

    return render(request, 'booking/seat_selection.html',{
        'showing': showing,
        'all_seats': all_seats,
        'voucher': voucher,
        'discount': discount,
    })

@login_required
def process_booking(request):
    if request.method == 'POST':
        showing_id = request.POST.get('showing_id')
        showing = get_object_or_404(Showing, id=showing_id)
        selected_seat_ids = request.POST.getlist('seats')

        booked_seats = Seat.objects.filter(
            is_booked=True, 
            cinema_room=showing.cinema_room
        ).values_list('id', flat=True)

        valid_seats = [
            int(seat_id) for seat_id in selected_seat_ids
            if int(seat_id) not in booked_seats
        ]

        if not valid_seats:
            return redirect('booking_cancel')

        # Calculate total ticket price
        total = 0
        price_map = {
            'adult': showing.movie.adult_price,
            'child': showing.movie.child_price
        }
        for seat_id in valid_seats:
            ticket_type = request.POST.get(f'ticket_type_{seat_id}', 'adult')
            total += price_map[ticket_type]

        # Apply Voucher Discount
        discount = 0
        voucher_id = request.session.get('voucher_id')
        voucher = None

        if voucher_id:
            try:
                voucher = Voucher.objects.get(id=voucher_id)
                discount = total * (voucher.discount / Decimal('100'))

            except Voucher.DoesNotExist:
                request.session['voucher_id'] = None
        
        # Updates the total if it has a voucher discount applied
        new_total = total - discount

        # Stripe payment integration
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'eur',
                    'product_data': {
                        'name': f'Tickets for {showing.movie}'
                    },
                    'unit_amount': int(new_total * 100),
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri(reverse('booking_success')),
            cancel_url=request.build_absolute_uri(reverse('booking_cancel')),
        )

        # Create booking with voucher details
        booking = Booking.objects.create(
            user=request.user,
            showing=showing,
            stripe_payment_id=session['id'],
            status='success',
            voucher=voucher,
            discount=discount
        )

        # Update booked seats and generate QR codes
        for seat_id in valid_seats:
            seat = Seat.objects.get(id=seat_id)
            seat.is_booked = True
            seat.save()
            ticket_type = request.POST.get(f'ticket_type_{seat_id}')

            qr_data = f"""MOVIE: {showing.movie.title}
SEAT: {seat.seat_number}
SCREEN: {showing.cinema_room.name}
TIME: {showing.time.strftime('%d %b %Y %H:%M')}"""

            qr = qrcode.make(qr_data)
            buffer = BytesIO()
            qr.save(buffer, format="PNG")

            ticket = Ticket.objects.create(
                booking=booking,
                seat=seat,
                ticket_type=ticket_type,
                price=price_map[ticket_type]
            )
            ticket.qr_code.save(f'qr_{ticket.id}.png', File(buffer))
            ticket.save()

        return redirect(session['url'])
    return redirect('home')

def booking_success(request):
    booking = Booking.objects.filter(
        user=request.user
    ).order_by('-created_at').first()
    
    return render(request, 'booking/booking_success.html', {
        'booking': booking,
    })

def booking_cancel(request):
    return render(request, 'booking/booking_cancel.html')

@login_required
def order_history(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    
    return render(request, 'booking/order_history.html', {
        'bookings': bookings,
    })

@login_required
def order_details(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    tickets = Ticket.objects.filter(booking=booking)
    total = sum(ticket.price for ticket in tickets)

    # Apply Voucher Discount
    discount = booking.discount if booking.voucher else 0
    final_total = total - discount

    return render(request, 'booking/order_details.html', {
        'booking': booking,
        'tickets': tickets,
        'total': total,
        'discount': discount,
        'final_total': final_total
    })