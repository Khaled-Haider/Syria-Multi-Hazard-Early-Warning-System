"""Run after new observations arrive (cron / Task Scheduler / Celery beat)."""
from django.core.management.base import BaseCommand
from hazards.services.alerting import evaluate_alerts


class Command(BaseCommand):
    help = "Re-evaluate thresholds and open/close alerts"

    def handle(self, *args, **options):
        opened, closed = evaluate_alerts()
        self.stdout.write(f"Opened {opened}, closed {closed} alerts.")
