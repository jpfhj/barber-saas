from django.http import HttpResponse


class HealthCheckMiddleware:
    """Responde /healthz/ antes de validar el dominio o forzar https.

    El chequeo de salud de la plataforma llega por http interno y con un
    Host que no es el público, así que debe atenderse antes que el resto.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/healthz/":
            return HttpResponse("ok", content_type="text/plain")
        return self.get_response(request)
