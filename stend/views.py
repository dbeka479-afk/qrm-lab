from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse

from .links import absolute_url


def home(request):
    return render(request, "stend/home.html")


def about(request):
    return render(request, "stend/about.html")


def robots_txt(request):
    sitemap = absolute_url(request, reverse("sitemap"))
    if settings.ALLOW_INDEXING:
        lines = ["User-agent: *", "Allow: /", "Disallow: /admin/", "", f"Sitemap: {sitemap}"]
    else:
        lines = ["User-agent: *", "Disallow: /"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")


def sitemap_xml(request):
    urls = [absolute_url(request, reverse("home")), absolute_url(request, reverse("about"))]
    return render(request, "stend/sitemap.xml", {"urls": urls}, content_type="application/xml")
