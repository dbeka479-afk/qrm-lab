from django.conf import settings


def absolute_url(request, path: str) -> str:
    """Полный адрес страницы.

    Если задан SITE_URL (например, https://qrmlab.pythonanywhere.com), адрес строится
    от него: так canonical, sitemap и robots.txt всегда указывают на https-адрес,
    даже если хостинг не передаёт Django заголовок о протоколе.
    """
    if settings.SITE_URL:
        return settings.SITE_URL + path
    return request.build_absolute_uri(path)
