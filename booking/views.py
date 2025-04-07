from django.shortcuts import render, get_object_or_404, redirect
from movies.models import Showing, Movie
from booking.models import Seat, Booking, Ticket
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.conf import settings
from django.core.files import File
from io import BytesIO
import uuid
import stripe
import qrcode

# Create your views here.

stripe.api_key = settings.STRIPE_SECRET_KEY

def booking_seat_selection(request, showing_id):
    showing = get_object_or_404(Showing, id=showing_id)
    
    all_seats = Seat.objects.filter(cinema_room=showing.cinema_room)
    
    return render(request, 'booking/seat_selection.html',{
        'showing': showing,
        'all_seats': all_seats,
    })

@login_required
def process_booking(request):
    if request.method == 'POST':
        showing_id = request.POST.get('showing_id')
        showing = get_object_or_404(Showing, id=showing_id)
        selected_seat_ids = request.POST.getlist('seats')
        
        booked_seats = Seat.objects.filter(
            is_booked=True, cinema_room=showing.cinema_room
        ).values_list('id', flat=True)
        
        valid_seats = [
            int(seat_id) for seat_id in selected_seat_ids
            if int(seat_id) not in booked_seats
        ]
        
        if not valid_seats:
            return redirect('booking_cancel')
        
        total = 0
        price_map = {
            'adult': showing.movie.adult_price,
            'child': showing.movie.child_price
        }
        for seat_id in valid_seats:
            ticket_type = request.POST.get(f'ticket_type_{seat_id}', 'adult')
            total += price_map[ticket_type]
            
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'eur',
                    'product_data': {
                        'name': f'Tickets for {showing.movie}'
                    },
                    'unit_amount': int(total * 100),
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri(reverse('booking_success')),
            cancel_url=request.build_absolute_uri(reverse('booking_cancel')),
        )
        
        booking = Booking.objects.create(
            user=request.user,
            showing=showing,
            stripe_payment_id=session.id,
            status='pending'
        )
        
        for seat_id in valid_seats:
            seat = Seat.objects.get(id=seat_id)
            seat.is_booked = True
            seat.save()
            ticket_type = request.POST.get(f'ticket_type_{seat_id}')
            
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr_data = f"""MOVIE: {showing.movie.title}
SEAT: {seat.seat_number}
SCREEN: {showing.cinema_room.name}
TIME: {showing.time.strftime('%d %b %Y %H:%M')}"""

            qr.add_data(qr_data)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            
            ticket = Ticket.objects.create(
                booking=booking,
                seat=seat,
                ticket_type=ticket_type,
                price=price_map[ticket_type]
            )
            ticket.qr_code.save(f'qr_{ticket.id}.png', File(buffer))
            ticket.save()
        
        return redirect(session.url)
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
    
    return render(request, 'booking/order_details.html', {
        'booking': booking,
        'tickets': tickets,
        'total': total
    })