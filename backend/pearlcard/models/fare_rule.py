from django.db import models

from core.models.base import AbstractBaseModel


class FareRule(AbstractBaseModel):
    """Model representing fare rules between zones."""

    from_zone = models.ForeignKey(
        "Zone",
        on_delete=models.CASCADE,
        related_name="fare_rules_from",
        help_text="Origin zone"
    )
    to_zone = models.ForeignKey(
        "Zone",
        on_delete=models.CASCADE,
        related_name="fare_rules_to",
        help_text="Destination zone"
    )
    fare_amount = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        help_text="Fare amount in currency units"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this fare rule is currently active"
    )

    class Meta:
        ordering = ["from_zone__number", "to_zone__number"]
        verbose_name = "Fare Rule"
        verbose_name_plural = "Fare Rules"
        unique_together = ["from_zone", "to_zone"]

    def __str__(self):
        return f"Zone {self.from_zone.number} → Zone {self.to_zone.number}: {self.fare_amount}"

    @property
    def is_same_zone(self):
        """Check if this is a same-zone fare rule."""
        return self.from_zone_id == self.to_zone_id
