"""Polymorphic utility class for fare calculations and journey processing."""

import logging
import secrets
import string
from decimal import Decimal
from typing import Dict, List, Optional, Tuple

from django.core.exceptions import ValidationError

from pearlcard.models import FareRule, Station, Zone

logger = logging.getLogger(__name__)


class FareUtils:
    """Polymorphic utility class for fare calculations and journey processing."""

    def __init__(self):
        """Initialize the fare utilities."""
        self._zones_cache: Dict[int, Zone] = {}
        self._stations_cache: Dict[int, Station] = {}
        self._fare_rules_cache: Dict[Tuple[int, int], FareRule] = {}

    def _load_zones_cache(self) -> None:
        """Load zones into cache for faster lookups."""
        if not self._zones_cache:
            zones = Zone.objects.filter(is_active=True)
            for zone in zones:
                self._zones_cache[zone.number] = zone

    def _load_stations_cache(self) -> None:
        """Load stations into cache for faster lookups."""
        if not self._stations_cache:
            stations = Station.objects.filter(is_active=True).select_related('zone')
            for station in stations:
                self._stations_cache[station.id] = station

    def _load_fare_rules_cache(self) -> None:
        """Load fare rules into cache for faster lookups."""
        if not self._fare_rules_cache:
            fare_rules = FareRule.objects.filter(is_active=True).select_related(
                'from_zone', 'to_zone'
            )
            for rule in fare_rules:
                key = (rule.from_zone.number, rule.to_zone.number)
                self._fare_rules_cache[key] = rule

    def validate_zone_number(self, zone_number: int) -> bool:
        """
        Validate if a zone number exists and is active.

        Args:
            zone_number: Zone number to validate

        Returns:
            True if zone is valid and active
        """
        self._load_zones_cache()
        return zone_number in self._zones_cache

    def validate_station_id(self, station_id: int) -> bool:
        """
        Validate if a station ID exists and is active.

        Args:
            station_id: Station ID to validate

        Returns:
            True if station is valid and active
        """
        self._load_stations_cache()
        return station_id in self._stations_cache

    def get_zone_by_number(self, zone_number: int) -> Optional[Zone]:
        """
        Get zone by number.

        Args:
            zone_number: Zone number

        Returns:
            Zone instance or None if not found
        """
        self._load_zones_cache()
        return self._zones_cache.get(zone_number)

    def get_station_by_id(self, station_id: int) -> Optional[Station]:
        """
        Get station by ID.

        Args:
            station_id: Station ID

        Returns:
            Station instance or None if not found
        """
        self._load_stations_cache()
        return self._stations_cache.get(station_id)

    def get_fare_rule(self, from_zone: int, to_zone: int) -> Optional[FareRule]:
        """
        Get fare rule for zone combination.

        Args:
            from_zone: Origin zone number
            to_zone: Destination zone number

        Returns:
            FareRule instance or None if not found
        """
        self._load_fare_rules_cache()
        return self._fare_rules_cache.get((from_zone, to_zone))

    def calculate_fare_amount(self, from_zone: int, to_zone: int) -> Decimal:
        """
        Calculate fare amount for zone combination.

        Args:
            from_zone: Origin zone number
            to_zone: Destination zone number

        Returns:
            Fare amount as Decimal

        Raises:
            ValidationError: If fare rule not found
        """
        fare_rule = self.get_fare_rule(from_zone, to_zone)
        if not fare_rule:
            raise ValidationError(f"No fare rule found for Zone {from_zone} to Zone {to_zone}")

        return fare_rule.fare_amount

    def format_fare_amount(self, amount: Decimal) -> str:
        """
        Format fare amount for display.

        Args:
            amount: Fare amount

        Returns:
            Formatted string with currency symbol
        """
        return f"${amount:.2f}"

    def get_all_active_zones(self) -> List[Zone]:
        """
        Get all active zones ordered by number.

        Returns:
            List of active Zone instances
        """
        return list(Zone.objects.filter(is_active=True).order_by('number'))

    def get_all_active_stations(self) -> List[Station]:
        """
        Get all active stations ordered by zone and name.

        Returns:
            List of active Station instances
        """
        return list(
            Station.objects.filter(is_active=True)
            .select_related('zone')
            .order_by('zone__number', 'name')
        )

    def get_stations_by_zone(self, zone_number: int) -> List[Station]:
        """
        Get all active stations in a specific zone.

        Args:
            zone_number: Zone number

        Returns:
            List of Station instances in the zone
        """
        return list(
            Station.objects.filter(
                zone__number=zone_number,
                zone__is_active=True,
                is_active=True
            ).select_related('zone').order_by('name')
        )

    def validate_journey_data(self, from_zone: int, to_zone: int) -> Dict[str, str]:
        """
        Validate journey data and return any errors.

        Args:
            from_zone: Origin zone number
            to_zone: Destination zone number

        Returns:
            Dictionary with validation errors (empty if valid)
        """
        errors = {}

        if not self.validate_zone_number(from_zone):
            errors['from_zone'] = f"Zone {from_zone} does not exist or is inactive"

        if not self.validate_zone_number(to_zone):
            errors['to_zone'] = f"Zone {to_zone} does not exist or is inactive"

        if not errors:  # Only check fare rule if zones are valid
            fare_rule = self.get_fare_rule(from_zone, to_zone)
            if not fare_rule:
                errors['fare_rule'] = f"No fare rule found for Zone {from_zone} to Zone {to_zone}"

        return errors

    def generate_card_number(self) -> str:
        """
        Generate a unique PearlCard number.

        Returns:
            Generated card number string
        """
        # Generate a 12-character alphanumeric card number
        characters = string.ascii_uppercase + string.digits
        card_number = ''.join(secrets.choice(characters) for _ in range(12))

        # Format as XXXX-XXXX-XXXX
        return f"{card_number[:4]}-{card_number[4:8]}-{card_number[8:12]}"

    def is_same_zone_journey(self, from_zone: int, to_zone: int) -> bool:
        """
        Check if journey is within the same zone.

        Args:
            from_zone: Origin zone number
            to_zone: Destination zone number

        Returns:
            True if same zone journey
        """
        return from_zone == to_zone

    def get_journey_distance_category(self, from_zone: int, to_zone: int) -> str:
        """
        Categorize journey by distance/zone difference.

        Args:
            from_zone: Origin zone number
            to_zone: Destination zone number

        Returns:
            Distance category string
        """
        if from_zone == to_zone:
            return "same_zone"

        zone_diff = abs(from_zone - to_zone)
        if zone_diff == 1:
            return "adjacent_zones"
        elif zone_diff == 2:
            return "two_zones_apart"
        else:
            return "distant_zones"

    def calculate_journey_duration(self, tap_in_time, tap_out_time) -> Optional[int]:
        """
        Calculate journey duration in minutes.

        Args:
            tap_in_time: Tap in datetime
            tap_out_time: Tap out datetime

        Returns:
            Duration in minutes or None if times not available
        """
        if not tap_in_time or not tap_out_time:
            return None

        duration = tap_out_time - tap_in_time
        return int(duration.total_seconds() / 60)

    def get_peak_hour_multiplier(self, journey_time) -> Decimal:
        """
        Get fare multiplier for peak hours (future enhancement).

        Args:
            journey_time: Journey time

        Returns:
            Multiplier (currently always 1.0)
        """
        # This is a placeholder for future peak hour pricing
        # Peak hours could be 7-9 AM and 5-7 PM
        return Decimal("1.0")

    def validate_daily_journey_limit(self, journeys_count: int) -> None:
        """
        Validate daily journey limit.

        Args:
            journeys_count: Number of journeys

        Raises:
            ValidationError: If limit exceeded
        """
        max_daily_journeys = 20
        if journeys_count > max_daily_journeys:
            raise ValidationError(f"Maximum {max_daily_journeys} journeys allowed per day")

    def get_fare_breakdown(self, from_zone: int, to_zone: int) -> Dict:
        """
        Get detailed fare breakdown for a journey.

        Args:
            from_zone: Origin zone number
            to_zone: Destination zone number

        Returns:
            Dictionary with fare breakdown details
        """
        base_fare = self.calculate_fare_amount(from_zone, to_zone)
        peak_multiplier = Decimal("1.0")  # Future enhancement

        return {
            "base_fare": base_fare,
            "peak_multiplier": peak_multiplier,
            "final_fare": base_fare * peak_multiplier,
            "is_same_zone": self.is_same_zone_journey(from_zone, to_zone),
            "distance_category": self.get_journey_distance_category(from_zone, to_zone),
            "formatted_fare": self.format_fare_amount(base_fare * peak_multiplier),
        }

    def bulk_validate_journeys(self, journeys_data: List[Dict]) -> List[Dict]:
        """
        Validate multiple journeys and return validation results.

        Args:
            journeys_data: List of journey data dictionaries

        Returns:
            List of validation results for each journey
        """
        results = []

        for i, journey in enumerate(journeys_data):
            from_zone = journey.get('from_zone')
            to_zone = journey.get('to_zone')

            validation_result = {
                "journey_index": i,
                "is_valid": True,
                "errors": {},
            }

            if from_zone is None or to_zone is None:
                validation_result["is_valid"] = False
                validation_result["errors"]["missing_data"] = "Both from_zone and to_zone are required"
            else:
                errors = self.validate_journey_data(from_zone, to_zone)
                if errors:
                    validation_result["is_valid"] = False
                    validation_result["errors"] = errors

            results.append(validation_result)

        return results

    def get_zone_statistics(self) -> Dict:
        """
        Get statistics about zones and their usage.

        Returns:
            Dictionary with zone statistics
        """
        zones = self.get_all_active_zones()

        stats = {
            "total_zones": len(zones),
            "zones": [],
        }

        for zone in zones:
            station_count = zone.stations.filter(is_active=True).count()
            stats["zones"].append({
                "number": zone.number,
                "name": zone.name,
                "station_count": station_count,
            })

        return stats

    def get_station_statistics(self) -> Dict:
        """
        Get statistics about stations.

        Returns:
            Dictionary with station statistics
        """
        stations = self.get_all_active_stations()

        # Group by zone
        zone_stations = {}
        for station in stations:
            zone_num = station.zone.number
            if zone_num not in zone_stations:
                zone_stations[zone_num] = []
            zone_stations[zone_num].append(station.name)

        return {
            "total_stations": len(stations),
            "stations_by_zone": zone_stations,
        }

    def clear_cache(self) -> None:
        """Clear all internal caches."""
        self._zones_cache.clear()
        self._stations_cache.clear()
        self._fare_rules_cache.clear()
        logger.info("Cleared all fare utils caches")


# Create a singleton instance for easy access
fare_utils = FareUtils()

