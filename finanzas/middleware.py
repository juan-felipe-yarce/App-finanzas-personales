import pytz
from django.utils import timezone

class TimezoneMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and hasattr(request.user, 'perfil'):
            timezone.activate(pytz.timezone('America/Lima'))
        else:
            timezone.deactivate()
        
        response = self.get_response(request)
        return response