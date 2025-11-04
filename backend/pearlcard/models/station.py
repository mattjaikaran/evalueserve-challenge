from django.db import models

from core.models.base import AbstractBaseModel


class Station(AbstractBaseModel):
    """Model representing a metro station."""

    name = models.CharField(
        max_length=200,
        unique=True,
        help_text="Station name"
    )
    code = models.CharField(
        max_length=10,
        unique=True,
        help_text="Station code (e.g., 'ST01', 'CEN')"
    )
    zone = models.ForeignKey(
        "Zone",
        on_delete=models.CASCADE,
        related_name="stations",
        help_text="Zone this station belongs to"
    )
    address = models.TextField(
        blank=True,
        help_text="Station address"
    )
    latitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        null=True,
        blank=True,
        help_text="Station latitude"
    )
    longitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        null=True,
        blank=True,
        help_text="Station longitude"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this station is currently active"
    )

    class Meta:
        ordering = ["zone__number", "name"]
        verbose_name = "Station"
        verbose_name_plural = "Stations"

    def __str__(self):
        return f"{self.name} (Zone {self.zone.number})"
