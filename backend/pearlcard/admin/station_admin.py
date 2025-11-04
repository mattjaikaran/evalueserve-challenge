from django.contrib import admin

from api.admin import ModelAdmin
from pearlcard.models import Station


@admin.register(Station)
class StationAdmin(ModelAdmin):
    """Admin interface for Station model."""

    list_display = ["name", "code", "zone", "is_active", "created_at"]
    list_filter = ["zone", "is_active", "created_at"]
    search_fields = ["name", "code", "address"]
    ordering = ["zone__number", "name"]
    readonly_fields = ["created_at", "updated_at"]

    fieldsets = (
        ("Station Information", {
            "fields": ("name", "code", "zone", "is_active")
        }),
        ("Location", {
            "fields": ("address", "latitude", "longitude"),
            "classes": ("collapse",)
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )

    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related("zone")
