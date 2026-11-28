from django.core.cache import cache
from django.db import connection
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.cache import cache_control, never_cache

from . import boundaries, drought_knowledge, flood_knowledge
from .services import summary

page_cache = cache_control(max_age=30)
api_cache = cache_control(public=True, max_age=30)


@page_cache
def dashboard(request):
    return render(request, "dashboard.html", {**summary.dashboard_snapshot(), "now": timezone.localtime()})


@page_cache
def hazard_detail(request, code):
    page = summary.hazard_page(code)
    if page is None or not page["subs"]:
        raise Http404("Unknown hazard")
    subs = page["subs"]
    selected = next((s for s in subs if s.code == request.GET.get("sub")), subs[0])
    return render(request, "hazard_detail.html", {
        "current_hazard": page["hazard"], "subs": subs, "selected": selected,
        "governorates": page["governorates"], "alerts": page["alerts"],
        "knowledge": _knowledge(selected),
    })


def _knowledge(selected):
    """Risk knowledge and indicator reference for the sub-hazards the workshop templates cover (else None)."""
    for module in (drought_knowledge, flood_knowledge):
        ctx = module.for_subhazard(selected.code)
        if ctx:
            return ctx
    return None


# ---- JSON API v1 (stable contract for mobile apps, partners, SMS gateways ...) ----
def _json_or_404(data, key=None):
    if data is None:
        return JsonResponse({"error": "unknown code"}, status=404)
    return JsonResponse({key: data} if key else data, safe=False)


@api_cache
def api_map(request):
    return _json_or_404(summary.map_data(request.GET.get("hazard"), request.GET.get("sub")), "governorates")


@api_cache
def api_timeseries(request):
    return _json_or_404(summary.timeseries(request.GET.get("sub", ""), request.GET.get("gov")))


@api_cache
def api_alerts(request):
    return _json_or_404(summary.alerts_json(request.GET.get("hazard")), "alerts")


def _no_boundaries(msg):
    return JsonResponse({"error": msg, "hint": "expected syr_admin0-3.geojson in the syr_admin_boundaries.geojson folder"}, status=404)


def api_boundaries(request):
    """Admin 0-3 boundary polygons (GeoJSON) from the syr_admin_boundaries.geojson folder.

    Boundaries change rarely, so browsers and nginx may keep them for an hour.
    """
    level = request.GET.get("level", "")
    if not level.isdigit() or int(level) not in boundaries.LEVELS:
        return _no_boundaries("level must be 0, 1, 2 or 3")
    path = boundaries.layer_path(int(level))
    if not path.is_file():
        return _no_boundaries(f"admin {level} boundaries are not installed")
    resp = FileResponse(open(path, "rb"), content_type="application/geo+json")
    resp["Cache-Control"] = "public, max-age=3600"
    return resp


@never_cache
def healthz(request):
    """For load balancers / Docker: 200 = database reachable."""
    status, code = {"database": "ok", "cache": "ok"}, 200
    try:
        connection.ensure_connection()
    except Exception:
        status["database"], code = "error", 503
    try:
        cache.set("ews:health", 1, 10)
        if cache.get("ews:health") != 1:
            raise RuntimeError
    except Exception:
        status["cache"] = "degraded"  # site still works without cache
    return JsonResponse(status, status=code)
