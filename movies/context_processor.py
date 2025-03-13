from movies.models import Showing

def get_monday_showings(request):
    showings = Showing.objects.filter(day="Monday")
    return {'monday_showings':showings}

def get_tuesday_showings(request):
    showings = Showing.objects.filter(day="Tuesday")
    return {'tuesday_showings':showings}

def get_wednesday_showings(request):
    showings = Showing.objects.filter(day="Wednesday")
    return {'wednesday_showings':showings}

def get_thursday_showings(request):
    showings = Showing.objects.filter(day="Thursday")
    return {'thursday_showings':showings}

def get_friday_showings(request):
    showings = Showing.objects.filter(day="Friday")
    return {'friday_showings':showings}

def get_saturday_showings(request):
    showings = Showing.objects.filter(day="Saturday")
    return {'saturday_showings':showings}

def get_sunday_showings(request):
    showings = Showing.objects.filter(day="Sunday")
    return {'sunday_showings':showings}