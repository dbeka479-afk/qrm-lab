"""Авторы исследования и сведения о проекте.

Имена на всех страницах сайта, в подвале и в данных для поисковиков
берутся только отсюда. Чтобы поменять имя или роль, правьте этот файл.
Написание совпадает с научной статьёй (Gylymi_maqala_FINAL.docx).
"""

PROJECT_YEAR = 2026
UNIVERSITY = "Satbayev University"
DEPARTMENT = "Кафедра кибербезопасности, обработки и хранения информации"
SPECIALTY = "6B06301"

# name — как на сайте; latin — как в англоязычной части статьи; role — вклад из статьи.
AUTHORS = [
    {"name": "Б. Прәлі", "latin": "B. Prali", "role": "Проведение тестирования"},
    {"name": "А. Ибрагим", "latin": "A. Ibragim", "role": "Сбор информации"},
    {"name": "А. Кусаинова", "latin": "A. Kussainova", "role": "Представление результатов"},
]

SUPERVISOR = {"name": "М. Аристомбаева", "role": "Научный руководитель"}

ARTICLE_TITLE = (
    "Memory Poisoning: экспериментальное исследование жизненного цикла "
    "недостоверной записи в долговременной памяти ИИ-ассистента"
)


def authors_line() -> str:
    """«Б. Прәлі, А. Ибрагим, А. Кусаинова»."""
    return ", ".join(a["name"] for a in AUTHORS)


def citation_authors() -> str:
    """Фамилия и инициал для библиографической ссылки: «Прәлі Б., Ибрагим А., Кусаинова А.»."""
    parts = []
    for a in AUTHORS:
        initial, surname = a["name"].split(" ", 1)
        parts.append(f"{surname} {initial}")
    return ", ".join(parts)
