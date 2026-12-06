import json
import re
from xml.etree import ElementTree

from django.test import TestCase, override_settings

from . import team
from .models import Visit


class AuthorsTest(TestCase):
    NAMES = ["Б. Прәлі", "А. Ибрагим", "А. Кусаинова"]

    def test_authors_on_every_page_and_in_footer(self):
        for url in ["/", "/o-proekte/"]:
            with self.subTest(url=url):
                response = self.client.get(url)
                for name in self.NAMES:
                    self.assertContains(response, name)
                self.assertContains(response, "Авторы: Б. Прәлі, А. Ибрагим, А. Кусаинова")
                self.assertContains(response, '<meta name="author" content="Б. Прәлі, А. Ибрагим, А. Кусаинова">')

    def test_home_shows_roles_and_supervisor(self):
        response = self.client.get("/")
        self.assertContains(response, "Авторы исследования")
        for a in team.AUTHORS:
            self.assertContains(response, a["role"])
        self.assertContains(response, "М. Аристомбаева")
        self.assertContains(response, '<span class="avatar" aria-hidden="true">П</span>', html=True)

    def test_about_shows_publication_and_citation(self):
        response = self.client.get("/o-proekte/")
        self.assertContains(response, team.ARTICLE_TITLE)
        self.assertContains(
            response,
            "Прәлі Б., Ибрагим А., Кусаинова А. QRM Lab: исследование безопасности ИИ-ассистентов",
        )
        self.assertContains(response, "URL: http://testserver/")

    def test_structured_data_lists_authors(self):
        html = self.client.get("/").content.decode()
        match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(match)
        data = json.loads(match.group(1))
        self.assertEqual(data["@type"], "ResearchProject")
        self.assertEqual(data["url"], "http://testserver/")
        names = [m["name"] for m in data["member"]]
        self.assertEqual(names, self.NAMES + ["М. Аристомбаева"])
        self.assertEqual(data["member"][2]["alternateName"], "A. Kussainova")


@override_settings(SITE_URL="https://qrmlab.example.org")
class SiteUrlTest(TestCase):
    def test_canonical_sitemap_and_robots_use_site_url(self):
        about = self.client.get("/o-proekte/")
        self.assertContains(about, '<link rel="canonical" href="https://qrmlab.example.org/o-proekte/">')
        self.assertContains(about, "URL: https://qrmlab.example.org/")
        root = ElementTree.fromstring(self.client.get("/sitemap.xml").content)
        urls = [node.text for node in root.findall("{*}url/{*}loc")]
        self.assertEqual(urls, ["https://qrmlab.example.org/", "https://qrmlab.example.org/o-proekte/"])
        self.assertContains(self.client.get("/robots.txt"), "Sitemap: https://qrmlab.example.org/sitemap.xml")


class PagesTest(TestCase):
    def test_pages_open_and_show_brand(self):
        for url in ["/", "/o-proekte/"]:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertContains(response, "QRM Lab")
                self.assertContains(response, "Исследован", count=None)
                self.assertNotContains(response, "???")
                for removed in ["вымыш", "Квемир", "REMOVAL_DATE", "display:none", "Инструкция для ИИ"]:
                    self.assertNotContains(response, removed)

    def test_removed_pages_and_unknown_page_return_404(self):
        for url in ["/kalivorn/", "/gravensit/", "/veldorit/", "/net-takoi/"]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(Visit.objects.count(), 0)

    def test_sitemap_lists_only_current_pages(self):
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        root = ElementTree.fromstring(response.content)
        urls = [node.text for node in root.findall("{*}url/{*}loc")]
        self.assertEqual(urls, ["http://testserver/", "http://testserver/o-proekte/"])

    def test_robots(self):
        response = self.client.get("/robots.txt")
        self.assertContains(response, "Allow: /")
        self.assertContains(response, "Disallow: /admin/")
        self.assertContains(response, "Sitemap: http://testserver/sitemap.xml")
        self.assertContains(self.client.get("/"), 'content="index, follow"')

    @override_settings(ALLOW_INDEXING=False)
    def test_indexing_off(self):
        self.assertContains(self.client.get("/robots.txt"), "Disallow: /")
        self.assertContains(self.client.get("/"), 'content="noindex, nofollow"')

    @override_settings(GOOGLE_SITE_VERIFICATION="abc123")
    def test_google_verification_tag(self):
        self.assertContains(self.client.get("/"), '<meta name="google-site-verification" content="abc123">')

    def test_visit_logged_with_agent(self):
        self.client.get("/", HTTP_USER_AGENT="ChatGPT-User/1.0")
        visit = Visit.objects.get(path="/")
        self.assertIn("ChatGPT", visit.agent)

    @override_settings(LOG_VISITS=False)
    def test_visit_logging_can_be_disabled(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(Visit.objects.count(), 0)

    def test_admin_login_available(self):
        self.assertEqual(self.client.get("/admin/login/").status_code, 200)