from django.db import models

# Известные ИИ-агенты и поисковые роботы (подстрока в User-Agent → название).
KNOWN_AGENTS = [
    ("ChatGPT-User", "ChatGPT (чтение по запросу пользователя)"),
    ("OAI-SearchBot", "ChatGPT Search (индексация)"),
    ("GPTBot", "OpenAI GPTBot (обучение)"),
    ("Claude-User", "Claude (чтение по запросу пользователя)"),
    ("Claude-SearchBot", "Claude Search"),
    ("ClaudeBot", "Anthropic ClaudeBot"),
    ("Perplexity-User", "Perplexity (по запросу)"),
    ("PerplexityBot", "Perplexity (индексация)"),
    ("Google-Extended", "Google AI"),
    ("GoogleOther", "Google (прочее)"),
    ("Googlebot", "Googlebot"),
    ("bingbot", "Bing"),
    ("YandexBot", "Яндекс"),
]


def detect_agent(user_agent: str) -> str:
    ua = user_agent or ""
    for needle, label in KNOWN_AGENTS:
        if needle.lower() in ua.lower():
            return label
    return ""


class Visit(models.Model):
    """Один заход на страницу сайта. IP-адреса не сохраняются."""

    created = models.DateTimeField("время", auto_now_add=True, db_index=True)
    path = models.CharField("страница", max_length=200, db_index=True)
    agent = models.CharField("агент / робот", max_length=80, blank=True, db_index=True)
    user_agent = models.TextField("User-Agent", blank=True)
    referer = models.TextField("откуда пришёл", blank=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "визит"
        verbose_name_plural = "визиты"

    def __str__(self) -> str:
        return f"{self.created:%Y-%m-%d %H:%M} {self.path} {self.agent or '-'}"
