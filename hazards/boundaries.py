"""Locates the administrative-boundary GeoJSON files (OCHA COD-AB, admin levels 0-3).

The files sit in ``syr_admin_boundaries.geojson/`` inside the project folder
(settings.EWS_BOUNDARY_DIR, resolved from BASE_DIR, so no absolute path is stored):
    syr_admin0.geojson  syr_admin1.geojson  syr_admin2.geojson  syr_admin3.geojson
"""
from pathlib import Path

LEVELS = (0, 1, 2, 3)


def boundary_dir():
    from django.conf import settings
    return Path(settings.EWS_BOUNDARY_DIR)


def layer_path(level):
    return boundary_dir() / f"syr_admin{int(level)}.geojson"
