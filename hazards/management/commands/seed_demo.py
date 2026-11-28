"""Loads the hazard catalogue and (optionally) synthetic demo observations.

    python manage.py seed_demo            # catalogue + demo data + alerts
    python manage.py seed_demo --reset    # wipe observations/alerts first (use this to replace old demo values)
    python manage.py seed_demo --no-demo  # catalogue only (for real data later)
"""
import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from hazards.catalog import DEMO_PROFILE, GOVERNORATES, HAZARDS, RETIRED_SUBHAZARDS
from hazards.models import Alert, Governorate, Hazard, Observation, SubHazard
from hazards.services.alerting import evaluate_alerts

# Position on a 0-3 scale: 0-1 = Normal, 1-2 = Watch, 2-3 = Warning (3+ would be Emergency).
# Each demo "tier" (see catalog.DEMO_PROFILE) draws values inside one range, so the demo shows a
# calm, regional pattern and never an Emergency.
TIERS = {"low": (0.10, 0.70), "mod-": (1.05, 1.40), "mod": (1.20, 1.65),
         "mod+": (1.55, 1.90), "high": (2.10, 2.50)}
INTEGER_UNITS = {"persons/week", "count/day", "per week", "per day", "ha/week"}


def demo_value(u, benign, thresholds, direction):
    """Value at position u on the 0-3 scale (works for 'high' and 'low' direction indicators)."""
    watch, warning, emergency = thresholds
    ref = benign
    if direction == "high" and ref >= watch:
        ref = watch - (warning - watch)
    if direction == "low" and ref <= watch:
        ref = watch + (watch - warning)
    knots = [ref, watch, warning, emergency]
    i = min(int(u), 2)
    return knots[i] + (u - i) * (knots[i + 1] - knots[i])


class Command(BaseCommand):
    help = "Load hazard catalogue and synthetic demo data"

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true")
        parser.add_argument("--no-demo", action="store_true")
        parser.add_argument("--days", type=int, default=14)
        parser.add_argument("--seed", type=int, default=7)

    def handle(self, *args, **o):
        if o["reset"]:
            Alert.objects.all().delete()
            Observation.objects.all().delete()

        for code, en, ar, lat, lon in GOVERNORATES:
            Governorate.objects.update_or_create(
                code=code, defaults=dict(name_en=en, name_ar=ar, lat=lat, lon=lon))

        demo_ranges = {}
        for i, h in enumerate(HAZARDS):
            hz, _ = Hazard.objects.update_or_create(
                code=h["code"], defaults=dict(name_en=h["name_en"], name_ar=h["name_ar"],
                                              description=h["description"], order=i))
            for j, s in enumerate(h["subs"]):
                t = s["thresholds"]
                SubHazard.objects.update_or_create(code=s["code"], defaults=dict(
                    hazard=hz, name_en=s["name_en"], name_ar=s["name_ar"],
                    indicator_name=s["indicator"], unit=s["unit"], direction=s["direction"],
                    t_watch=t[0], t_warning=t[1], t_emergency=t[2], order=j))
                demo_ranges[s["code"]] = s["demo"]
        removed, _ = SubHazard.objects.filter(code__in=RETIRED_SUBHAZARDS).delete()
        if removed:
            self.stdout.write(f"Removed retired sub-hazards: {', '.join(RETIRED_SUBHAZARDS)}.")
        self.stdout.write(self.style.SUCCESS("Catalogue loaded."))

        if o["no_demo"]:
            return

        rng = random.Random(o["seed"])
        now = timezone.now().replace(minute=0, second=0, microsecond=0)
        batch = []
        for sub in SubHazard.objects.all():
            benign = demo_ranges[sub.code][0]
            t = (sub.t_watch, sub.t_warning, sub.t_emergency)
            profile = DEMO_PROFILE.get(sub.code, {})
            for gov in Governorate.objects.all():
                lo, hi = TIERS[profile.get(gov.code, "low")]
                for d in range(o["days"], -1, -1):
                    value = demo_value(rng.uniform(lo, hi), benign, t, sub.direction)
                    # whole numbers for counts of people / events (rounded down so the level is kept)
                    value = int(value) if sub.unit in INTEGER_UNITS and sub.direction == "high" else round(value, 2)
                    batch.append(Observation(subhazard=sub, governorate=gov,
                                             observed_at=now - timedelta(days=d),
                                             value=value, source="demo (synthetic)"))
        Observation.objects.bulk_create(batch, batch_size=1000, ignore_conflicts=True)
        opened, closed = evaluate_alerts()
        self.stdout.write(self.style.SUCCESS(
            f"{len(batch)} demo observations created; {opened} alerts opened."))
