from django.contrib import admin
from django.urls import path

from stend import views

urlpatterns = [
    path("", views.home, name="home"),
    path("o-proekte/", views.about, name="about"),
    path("robots.txt", views.robots_txt, name="robots"),
    path("sitemap.xml", views.sitemap_xml, name="sitemap"),
    path("admin/", admin.site.urls),
]
