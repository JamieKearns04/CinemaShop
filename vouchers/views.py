from django.shortcuts import redirect
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Voucher 
from .forms import VoucherApplyForm

def voucher_apply(request):
    now = timezone.now()
    form = VoucherApplyForm(request.POST)

    if form.is_valid():
        code = form.cleaned_data['code']
        try:
            voucher = Voucher.objects.get(
                code__iexact=code, 
                valid_from__lte=now, 
                valid_to__gte=now, 
                active=True
            )

            request.session['voucher_id'] = voucher.id
            
        except Voucher.DoesNotExist:
            request.session['voucher_id'] = None
        
    showing_id = request.session.get('showing_id')

    if showing_id:
        return redirect('seat_selection', showing_id=showing_id)

    else:
        # Update html later with these messages - jamie
        messages.error(request, "Missing showing information. Please select a movie first.")
        return redirect('movie_list')