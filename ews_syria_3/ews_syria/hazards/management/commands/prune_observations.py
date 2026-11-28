"""Keeps the database small: python manage.py prune_observations --keep-days 365"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from hazards.models import Alert, Observation


class Command(BaseCommand):
    help = "Delete old observations and closed alerts"

    def add_arguments(self, parser):
        parser.add_argument("--keep-days", type=int, default=365)

    def handle(self, *args, **o):
        cutoff = timezone.now() - timedelta(days=o["keep_days"])
        n, _ = Observation.objects.filter(observed_at__lt=cutoff).delete()
        m, _ = Alert.objects.filter(is_active=False, closed_at__lt=cutoff).delete()
        self.stdout.write(f"Deleted {n} observations and {m} closed alerts older than {o['keep_days']} days.")
