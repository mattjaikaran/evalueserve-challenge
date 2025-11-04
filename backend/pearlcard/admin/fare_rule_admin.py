from django.contrib import admin

from api.admin import ModelAdmin
from pearlcard.models import FareRule


@admin.register(FareRule)
class FareRuleAdmin(ModelAdmin):
    """Admin interface for FareRule model."""

    list_display = ["from_zone", "to_zone", "fare_amount", "is_same_zone", "is_active", "created_at"]
    list_filter = ["from_zone", "to_zone", "is_active", "created_at"]
    search_fields = ["from_zone__name", "to_zone__name"]
    ordering = ["from_zone__number", "to_zone__number"]
    readonly_fields = ["created_at", "updated_at", "is_same_zone"]

    fieldsets = (
        ("Fare Rule", {
            "fields": ("from_zone", "to_zone", "fare_amount", "is_active")
        }),
        ("Information", {
            "fields": ("is_same_zone",),
            "classes": ("collapse",)
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )

    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related("from_zone", "to_zone")

    def is_same_zone(self, obj):
        """Display if this is a same-zone fare rule."""
        return obj.is_same_zone
    is_same_zone.boolean = True
    is_same_zone.short_description = "Same Zone"
