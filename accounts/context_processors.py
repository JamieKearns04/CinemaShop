def manager_status(request):
    return {
        'is_manager': request.user.groups.filter(name='Manager').exists() if request.user.is_authenticated else False
    }