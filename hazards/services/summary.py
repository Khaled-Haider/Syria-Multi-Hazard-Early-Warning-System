"""Read-side helpers for the dashboard and the JSON API.

Every public function is cached (see cache.py), so page views do not hit the
database no matter how many people are connected.
"""
from collections import defaultdict
from datetime import timedelta

from django.db.models import Avg, Q
from django.db.models.functions import TruncDate
from django.utils import timezone

from ..catalog import PCODE_BY_GOV
from ..models import LEVEL_SLUGS, Alert, Governorate, Hazard, Level, Observation, SubHazard
from .cache import cached


def _active():
    now = timezone.now()
    return (Alert.objects.filter(is_active=True)
            .filter(Q(expires_at__isnull=True) | Q(expires_at__gt=now))
            .select_related("subhazard__hazard", "governorate"))


# ---- valid codes (protects the cache from junk keys) -------------------------
def valid_codes():
    return cached("valid_codes", lambda: {
        "hazards": set(Hazard.objects.values_list("code", flat=True)),
        "subs": set(SubHazard.objects.values_list("code", flat=True)),
        "govs": set(Governorate.objects.values_list("code", flat=True)),
    })


# ---- navigation + national overview ------------------------------------------
def hazard_levels():
    def build():
        top = defaultdict(lambda: 1)
        for a in _active():
            hid = a.subhazard.hazard_id
            top[hid] = max(top[hid], a.level)
        return [{"hazard": h, "level": top[h.id], "slug": LEVEL_SLUGS[top[h.id]]}
                for h in Hazard.objects.all()]
    return cached("hazard_levels", build)


def dashboard_snapshot():
    def build():
        alerts = list(_active())
        govs = list(Governorate.objects.all())
        cell, counts = defaultdict(lambda: 1), defaultdict(int)
        for a in alerts:
            key = (a.subhazard.hazard_id, a.governorate_id)
            cell[key] = max(cell[key], a.level)
            counts[a.level] += 1
        rows = []
        for h in Hazard.objects.all():
            cells = [{"gov": g, "level": cell[(h.id, g.id)], "slug": LEVEL_SLUGS[cell[(h.id, g.id)]]}
                     for g in govs]
            rows.append({"hazard": h, "cells": cells})
        total = len(alerts)
        count_list = [{"level": lv.value, "label": lv.label, "slug": LEVEL_SLUGS[lv.value],
                       "n": counts[lv.value], "pct": round(100 * counts[lv.value] / total, 1) if total else 0}
                      for lv in (Level.EMERGENCY, Level.WARNING, Level.WATCH)]
        recent = sorted(alerts, key=lambda a: (-a.level, -a.issued_at.timestamp()))[:12]
        return {"govs": govs, "rows": rows, "counts": count_list,
                "total_alerts": total, "recent_alerts": recent}
    return cached("dashboard", build)


# ---- hazard page ----------------------------------------------------------------
def hazard_page(code):
    if code not in valid_codes()["hazards"]:
        return None

    def build():
        hazard = Hazard.objects.get(code=code)
        return {"hazard": hazard,
                "subs": list(hazard.subhazards.all()),
                "governorates": list(Governorate.objects.all()),
                "alerts": list(_active().filter(subhazard__hazard=hazard))}
    return cached(f"page:{code}", build)


# ---- API payloads (None = unknown code -> 404) -----------------------------------
def map_data(hazard_code=None, sub_code=None):
    codes = valid_codes()
    if (hazard_code and hazard_code not in codes["hazards"]) or (sub_code and sub_code not in codes["subs"]):
        return None

    def build():
        qs = _active()
        if sub_code:
            qs = qs.filter(subhazard__code=sub_code)
        elif hazard_code:
            qs = qs.filter(subhazard__hazard__code=hazard_code)
        by_gov = defaultdict(list)
        for a in qs:
            by_gov[a.governorate_id].append(a)
        out = []
        for g in Governorate.objects.all():
            alerts = sorted(by_gov.get(g.id, []), key=lambda a: -a.level)
            level = alerts[0].level if alerts else 1
            out.append({
                "id": g.id, "code": g.code, "pcode": PCODE_BY_GOV.get(g.code, ""), "name_en": g.name_en, "name_ar": g.name_ar,
                "lat": g.lat, "lon": g.lon, "level": level, "slug": LEVEL_SLUGS[level],
                "alerts": [{"hazard": a.subhazard.hazard.name_en, "subhazard": a.subhazard.name_en,
                            "level": a.level, "label": a.get_level_display(), "message": a.message}
                           for a in alerts]})
        return out
    return cached(f"map:{hazard_code or '-'}:{sub_code or '-'}", build)


def timeseries(sub_code, gov_code=None, days=14):
    codes = valid_codes()
    if sub_code not in codes["subs"] or (gov_code and gov_code not in codes["govs"]):
        return None

    def build():
        sub = SubHazard.objects.get(code=sub_code)
        gov = Governorate.objects.get(code=gov_code) if gov_code else None
        qs = Observation.objects.filter(subhazard=sub, observed_at__gte=timezone.now() - timedelta(days=days))
        if gov:
            qs = qs.filter(governorate=gov)
        rows = (qs.annotate(day=TruncDate("observed_at")).values("day")
                .annotate(v=Avg("value")).order_by("day"))
        return {"labels": [r["day"].isoformat() for r in rows],
                "values": [round(r["v"], 2) for r in rows],
                "thresholds": sub.thresholds, "direction": sub.direction,
                "indicator": sub.indicator_name, "unit": sub.unit,
                "scope": gov.name_en if gov else "Syria (mean of governorates)"}
    return cached(f"ts:{sub_code}:{gov_code or 'all'}:{days}", build)


def alerts_json(hazard_code=None):
    if hazard_code and hazard_code not in valid_codes()["hazards"]:
        return None

    def build():
        qs = _active()
        if hazard_code:
            qs = qs.filter(subhazard__hazard__code=hazard_code)
        return [{"id": a.id, "hazard": a.subhazard.hazard.code, "subhazard": a.subhazard.code,
                 "governorate": a.governorate.code, "level": a.level, "level_name": a.get_level_display(),
                 "origin": a.origin, "message": a.message, "issued_at": a.issued_at.isoformat(),
                 "expires_at": a.expires_at.isoformat() if a.expires_at else None}
                for a in qs.order_by("-level", "-issued_at")]
    return cached(f"alerts:{hazard_code or '-'}", build)


def warm_cache():
    """Pre-compute everything so the first visitors after an update are not slow."""
    hazard_levels()
    dashboard_snapshot()
    map_data()
    alerts_json()
    for h in Hazard.objects.all():
        hazard_page(h.code)
        map_data(h.code)
    for s in SubHazard.objects.all():
        map_data(sub_code=s.code)
        timeseries(s.code)
