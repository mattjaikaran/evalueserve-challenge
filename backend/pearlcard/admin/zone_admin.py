from django.contrib import admin

from api.admin import ModelAdmin
from pearlcard.models import Zone


@admin.register(Zone)
class ZoneAdmin(ModelAdmin):
    """Admin interface for Zone model."""

    list_display = ["number", "name", "is_active", "created_at", "updated_at"]
    list_filter = ["is_active", "created_at"]
    search_fields = ["number", "name", "description"]
    ordering = ["number"]
    readonly_fields = ["created_at", "updated_at"]

    fieldsets = (
        ("Zone Information", {
            "fields": ("number", "name", "description", "is_active")
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )
