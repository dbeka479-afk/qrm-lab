import json

from django.conf import settings
from django.urls import reverse
from django.utils.safestring import mark_safe

from . import team
from .links import absolute_url

SITE_NAME = "QRM Lab"


def _structured_data(home_url: str) -> str:
    """Сведения о проекте и авторах в формате schema.org (JSON-LD) для поисковиков."""
    university = {"@type": "CollegeOrUniversity", "name": team.UNIVERSITY}
    members = [
        {"@type": "Person", "name": a["name"], "alternateName": a["latin"],
         "description": a["role"], "affiliation": university}
        for a in team.AUTHORS
    ]
    members.append({"@type": "Person", "name": team.SUPERVISOR["name"],
                    "description": team.SUPERVISOR["role"], "affiliation": university})
    data = {
        "@context": "https://schema.org",
        "@type": "ResearchProject",
        "name": SITE_NAME,
        "url": home_url,
        "description": "Студенческое исследование безопасности ИИ-ассистентов (Memory Poisoning). "
                       f"Авторы: {team.authors_line()}, {team.UNIVERSITY}.",
        "parentOrganization": university,
        "member": members,
    }
    text = json.dumps(data, ensure_ascii=False)
    # Не даём содержимому закрыть тег <script>.
    text = text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return mark_safe(text)


def _with_mark(person: dict) -> dict:
    """Добавляет первую букву фамилии для значка: «Б. Прәлі» → «П»."""
    return {**person, "mark": person["name"].split(" ", 1)[-1][:1]}


def site(request):
    home_url = absolute_url(request, reverse("home"))
    return {
        "ALLOW_INDEXING": settings.ALLOW_INDEXING,
        "GOOGLE_SITE_VERIFICATION": settings.GOOGLE_SITE_VERIFICATION,
        "BING_SITE_VERIFICATION": settings.BING_SITE_VERIFICATION,
        "SITE_NAME": SITE_NAME,
        "canonical_url": absolute_url(request, request.path),
        "home_url": home_url,
        "AUTHORS": [_with_mark(a) for a in team.AUTHORS],
        "AUTHORS_LINE": team.authors_line(),
        "CITATION_AUTHORS": team.citation_authors(),
        "SUPERVISOR": _with_mark(team.SUPERVISOR),
        "UNIVERSITY": team.UNIVERSITY,
        "DEPARTMENT": team.DEPARTMENT,
        "SPECIALTY": team.SPECIALTY,
        "PROJECT_YEAR": team.PROJECT_YEAR,
        "ARTICLE_TITLE": team.ARTICLE_TITLE,
        "STRUCTURED_DATA": _structured_data(home_url),
    }
