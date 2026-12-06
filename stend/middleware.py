from django.conf import settings

from .models import Visit, detect_agent

# Статические файлы и административные страницы не записываем.
_SKIP_PREFIXES = ("/static/", "/admin/", "/favicon")


class VisitLogMiddleware:
    """Записывает посещения общедоступных страниц сайта."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if getattr(settings, "LOG_VISITS", False) and request.method in ("GET", "HEAD"):
            path = request.path
            if not path.startswith(_SKIP_PREFIXES) and response.status_code < 400:
                ua = request.META.get("HTTP_USER_AGENT", "")[:1000]
                try:
                    Visit.objects.create(
                        path=path[:200],
                        agent=detect_agent(ua),
                        user_agent=ua,
                        referer=request.META.get("HTTP_REFERER", "")[:1000],
                    )
                except Exception:  # журнал не должен ломать сайт
                    pass
        return response
