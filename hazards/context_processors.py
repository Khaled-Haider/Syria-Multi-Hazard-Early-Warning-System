from django.conf import settings
from django.db.utils import OperationalError, ProgrammingError


def nav(request):
    """Hazard list (with current alert level) and map settings for every template."""
    extra = {"tile_url": settings.EWS_TILE_URL, "tile_attribution": settings.EWS_TILE_ATTRIBUTION}
    try:
        from .services.summary import hazard_levels
        return {"nav_hazards": hazard_levels(), **extra}
    except (OperationalError, ProgrammingError):
        return {"nav_hazards": [], **extra}  # database not migrated yet
