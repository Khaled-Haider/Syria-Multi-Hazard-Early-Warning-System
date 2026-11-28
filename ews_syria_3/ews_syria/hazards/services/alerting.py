"""Alert engine.

Compares the latest observation of each sub-hazard/governorate with its
thresholds and opens, keeps or closes AUTOMATIC alerts. Alerts issued manually
by forecasters (origin='manual') are never touched, except that they close
when their expiry time passes. Runs in one transaction, then refreshes caches.
"""
import logging

from django.db import transaction
from django.utils import timezone

from ..models import Alert, Governorate, Level, Observation, SubHazard
from .cache import invalidate

log = logging.getLogger("hazards.alerting")


def evaluate_alerts():
    now = timezone.now()
    opened = closed = 0
    govs = list(Governorate.objects.all())
    with transaction.atomic():
        closed += Alert.objects.filter(is_active=True, expires_at__lte=now).update(
            is_active=False, closed_at=now)
        active = {(a.subhazard_id, a.governorate_id): a
                  for a in Alert.objects.filter(is_active=True, origin=Alert.Origin.AUTO)}
        for sub in SubHazard.objects.select_related("hazard"):
            for gov in govs:
                obs = (Observation.objects.filter(subhazard=sub, governorate=gov)
                       .order_by("-observed_at").first())
                if obs is None:
                    continue
                level = sub.classify(obs.value)
                current = active.get((sub.id, gov.id))
                if current and current.level == level:
                    continue
                if current:
                    current.is_active = False
                    current.closed_at = now
                    current.save(update_fields=["is_active", "closed_at"])
                    closed += 1
                if level >= Level.WATCH:
                    msg = (f"{sub.indicator_name}: {obs.value:g} {sub.unit} in {gov.name_en} "
                           f"– {Level(level).label} level")
                    Alert.objects.create(subhazard=sub, governorate=gov, level=level, message=msg,
                                         origin=Alert.Origin.AUTO)
                    opened += 1
    refresh_caches()
    return opened, closed


def refresh_caches():
    from .summary import warm_cache
    invalidate()
    try:
        warm_cache()
    except Exception:
        log.warning("cache warm-up failed", exc_info=True)
