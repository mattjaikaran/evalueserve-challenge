from django.contrib import admin

from api.admin import ModelAdmin
from pearlcard.models import Journey


@admin.register(Journey)
class JourneyAdmin(ModelAdmin):
    """Admin interface for Journey model."""

    list_display = [
        "card_number", "from_station", "to_station", "fare_amount",
        "journey_date", "journey_time", "created_at"
    ]
    list_filter = [
        "journey_date", "from_station__zone", "to_station__zone",
        "created_at"
    ]
    search_fields = [
        "card_number", "from_station__name", "to_station__name"
    ]
    ordering = ["-journey_date", "-journey_time"]
    readonly_fields = ["created_at", "updated_at", "from_zone", "to_zone", "is_same_zone"]
    date_hierarchy = "journey_date"

    fieldsets = (
        ("Journey Information", {
            "fields": ("card_number", "from_station", "to_station", "fare_amount")
        }),
        ("Timing", {
            "fields": ("journey_date", "journey_time", "tap_in_time", "tap_out_time")
        }),
        ("Zone Information", {
            "fields": ("from_zone", "to_zone", "is_same_zone"),
            "classes": ("collapse",)
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )

    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related(
            "from_station", "to_station", "from_station__zone", "to_station__zone"
        )

    def from_zone(self, obj):
        """Display origin zone."""
        return f"Zone {obj.from_station.zone.number}"
    from_zone.short_description = "From Zone"

    def to_zone(self, obj):
        """Display destination zone."""
        return f"Zone {obj.to_station.zone.number}"
    to_zone.short_description = "To Zone"

    def is_same_zone(self, obj):
        """Display if journey is within same zone."""
        return obj.is_same_zone
    is_same_zone.boolean = True
    is_same_zone.short_description = "Same Zone"
