from django.db import models

from core.models.base import AbstractBaseModel


class Zone(AbstractBaseModel):
    """Model representing a fare zone in the metro system."""

    number = models.PositiveIntegerField(
        unique=True,
        help_text="Zone number (1, 2, 3, etc.)"
    )
    name = models.CharField(
        max_length=100,
        help_text="Zone name (e.g., 'Zone 1', 'Central Zone')"
    )
    description = models.TextField(
        blank=True,
        help_text="Optional description of the zone"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this zone is currently active"
    )

    class Meta:
        ordering = ["number"]
        verbose_name = "Zone"
        verbose_name_plural = "Zones"

    def __str__(self):
        return f"Zone {self.number}"
