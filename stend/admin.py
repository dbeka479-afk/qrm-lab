from django.contrib import admin

from .models import Visit

admin.site.site_header = "QRM Lab"
admin.site.site_title = "QRM Lab"


@admin.register(Visit)
class VisitAdmin(admin.ModelAdmin):
    list_display = ("created", "path", "agent", "user_agent")
    list_filter = ("agent", "path")
    search_fields = ("user_agent", "path", "referer")
    date_hierarchy = "created"
    readonly_fields = ("created", "path", "agent", "user_agent", "referer")
