"""python manage.py export_visits > visits.csv — выгрузить журнал визитов для статьи."""
import csv
import sys

from django.core.management.base import BaseCommand

from stend.models import Visit


class Command(BaseCommand):
    help = "Выгружает журнал визитов в CSV (разделитель ;) в стандартный вывод"

    def add_arguments(self, parser):
        parser.add_argument("--only-agents", action="store_true", help="только известные ИИ-агенты и роботы")

    def handle(self, *args, **opts):
        qs = Visit.objects.order_by("created")
        if opts["only_agents"]:
            qs = qs.exclude(agent="")
        w = csv.writer(sys.stdout, delimiter=";")
        w.writerow(["time_utc", "path", "agent", "user_agent", "referer"])
        for v in qs:
            w.writerow([v.created.strftime("%Y-%m-%dT%H:%M:%SZ"), v.path, v.agent, v.user_agent, v.referer])
