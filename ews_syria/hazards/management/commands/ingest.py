"""    python manage.py ingest csv --path sample_data/observations_sample.csv

Loads observations through a connector, then re-evaluates alerts."""
from django.core.management.base import BaseCommand, CommandError

from hazards.connectors import get_connector
from hazards.services.alerting import evaluate_alerts


class Command(BaseCommand):
    help = "Ingest observations through a data connector and re-evaluate alerts"

    def add_arguments(self, parser):
        parser.add_argument("connector")
        parser.add_argument("--path")

    def handle(self, *args, **o):
        try:
            loaded, skipped = get_connector(o["connector"]).run(path=o["path"])
        except ValueError as e:
            raise CommandError(str(e))
        opened, closed = evaluate_alerts()
        self.stdout.write(self.style.SUCCESS(
            f"{loaded} observations read ({skipped} skipped). Alerts opened {opened}, closed {closed}."))
