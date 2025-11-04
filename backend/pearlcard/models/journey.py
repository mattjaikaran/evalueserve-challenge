from django.db import models
from django.utils import timezone

from core.models.base import AbstractBaseModel


class Journey(AbstractBaseModel):
    """Model representing a single journey on the metro system."""

    from_station = models.ForeignKey(
        "Station",
        on_delete=models.CASCADE,
        related_name="journeys_from",
        help_text="Origin station"
    )
    to_station = models.ForeignKey(
        "Station",
        on_delete=models.CASCADE,
        related_name="journeys_to",
        help_text="Destination station"
    )
    journey_date = models.DateField(
        default=timezone.now,
        help_text="Date of the journey"
    )
    journey_time = models.TimeField(
        default=timezone.now,
        help_text="Time of the journey"
    )
    fare_amount = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        help_text="Calculated fare amount for this journey"
    )
    card_number = models.CharField(
        max_length=50,
        help_text="PearlCard number used for this journey"
    )

    # Optional fields for tracking
    tap_in_time = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Time when card was tapped at origin"
    )
    tap_out_time = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Time when card was tapped at destination"
    )

    class Meta:
        ordering = ["-journey_date", "-journey_time"]
        verbose_name = "Journey"
        verbose_name_plural = "Journeys"
        indexes = [
            models.Index(fields=["journey_date", "card_number"]),
            models.Index(fields=["from_station", "to_station"]),
        ]

    def __str__(self):
        return f"{self.from_station.name} → {self.to_station.name} ({self.journey_date})"

    @property
    def from_zone(self):
        """Get the origin zone."""
        return self.from_station.zone

    @property
    def to_zone(self):
        """Get the destination zone."""
        return self.to_station.zone

    @property
    def is_same_zone(self):
        """Check if journey is within the same zone."""
        return self.from_station.zone_id == self.to_station.zone_id
