from django.contrib import admin

from .models import Alert, Governorate, Hazard, Observation, SubHazard
from .services.alerting import refresh_caches


class RefreshCacheMixin:
    """Edits made in the admin appear on the public dashboard immediately."""
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        refresh_caches()

    def delete_model(self, request, obj):
        super().delete_model(request, obj)
        refresh_caches()

    def delete_queryset(self, request, queryset):
        super().delete_queryset(request, queryset)
        refresh_caches()


class SubHazardInline(admin.TabularInline):
    model = SubHazard
    extra = 0
    fields = ("code", "name_en", "name_ar", "indicator_name", "unit", "direction",
              "t_watch", "t_warning", "t_emergency", "order")


@admin.register(Hazard)
class HazardAdmin(RefreshCacheMixin, admin.ModelAdmin):
    list_display = ("order", "name_en", "name_ar", "code")
    inlines = [SubHazardInline]


@admin.register(SubHazard)
class SubHazardAdmin(RefreshCacheMixin, admin.ModelAdmin):
    list_display = ("name_en", "hazard", "indicator_name", "unit", "direction",
                    "t_watch", "t_warning", "t_emergency")
    list_filter = ("hazard",)


@admin.register(Governorate)
class GovernorateAdmin(RefreshCacheMixin, admin.ModelAdmin):
    list_display = ("name_en", "name_ar", "lat", "lon")


@admin.register(Observation)
class ObservationAdmin(admin.ModelAdmin):
    list_display = ("subhazard", "governorate", "observed_at", "value", "source")
    list_filter = ("subhazard__hazard", "subhazard", "governorate")
    date_hierarchy = "observed_at"


@admin.register(Alert)
class AlertAdmin(RefreshCacheMixin, admin.ModelAdmin):
    """Forecasters can issue, extend or close alerts by hand (human-in-the-loop)."""
    list_display = ("issued_at", "level", "subhazard", "governorate", "origin", "is_active", "expires_at")
    list_filter = ("level", "is_active", "origin", "subhazard__hazard")
    readonly_fields = ("origin", "issued_at", "closed_at")

    def save_model(self, request, obj, form, change):
        if not change:
            obj.origin = Alert.Origin.MANUAL
        super().save_model(request, obj, form, change)
