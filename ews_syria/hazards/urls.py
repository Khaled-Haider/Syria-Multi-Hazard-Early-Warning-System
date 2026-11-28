from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("hazard/<slug:code>/", views.hazard_detail, name="hazard_detail"),
    path("api/v1/map/", views.api_map, name="api_map"),
    path("api/v1/timeseries/", views.api_timeseries, name="api_timeseries"),
    path("api/v1/alerts/", views.api_alerts, name="api_alerts"),
    path("api/v1/boundaries/", views.api_boundaries, name="api_boundaries"),
    path("healthz/", views.healthz, name="healthz"),
]
