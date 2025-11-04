"""Fare calculation service for PearlCard system."""

import logging
from decimal import Decimal
from typing import Dict, List, Tuple

from django.core.exceptions import ValidationError
from django.db import transaction

from pearlcard.models import FareRule, Journey, Station, Zone
from pearlcard.schemas.journey_schema import JourneyInput

logger = logging.getLogger(__name__)


class FareCalculationError(Exception):
    """Custom exception for fare calculation errors."""
    pass


class FareService:
    """Service for handling fare calculations and journey processing."""

    def __init__(self):
        """Initialize the fare service."""
        self._fare_rules_cache: Dict[Tuple[int, int], Decimal] = {}
        self._zones_cache: Dict[int, Zone] = {}
        self._stations_cache: Dict[int, Station] = {}

    def _load_fare_rules_cache(self) -> None:
        """Load fare rules into cache for faster lookups."""
        if not self._fare_rules_cache:
            fare_rules = FareRule.objects.filter(is_active=True).select_related(
                'from_zone', 'to_zone'
            )
            for rule in fare_rules:
                key = (rule.from_zone.number, rule.to_zone.number)
                self._fare_rules_cache[key] = rule.fare_amount
            logger.info(f"Loaded {len(self._fare_rules_cache)} fare rules into cache")

    def _load_zones_cache(self) -> None:
        """Load zones into cache for faster lookups."""
        if not self._zones_cache:
            zones = Zone.objects.filter(is_active=True)
            for zone in zones:
                self._zones_cache[zone.number] = zone
            logger.info(f"Loaded {len(self._zones_cache)} zones into cache")

    def _load_stations_cache(self) -> None:
        """Load stations into cache for faster lookups."""
        if not self._stations_cache:
            stations = Station.objects.filter(is_active=True).select_related('zone')
            for station in stations:
                self._stations_cache[station.id] = station
            logger.info(f"Loaded {len(self._stations_cache)} stations into cache")

    def _ensure_caches_loaded(self) -> None:
        """Ensure all caches are loaded."""
        self._load_fare_rules_cache()
        self._load_zones_cache()
        self._load_stations_cache()

    def get_fare_for_zones(self, from_zone: int, to_zone: int) -> Decimal:
        """
        Get fare amount for travel between two zones.
        
        Args:
            from_zone: Origin zone number
            to_zone: Destination zone number
            
        Returns:
            Fare amount as Decimal
            
        Raises:
            FareCalculationError: If fare rule not found
        """
        self._ensure_caches_loaded()
        
        # Validate zones exist
        if from_zone not in self._zones_cache:
            raise FareCalculationError(f"Zone {from_zone} not found or inactive")
        if to_zone not in self._zones_cache:
            raise FareCalculationError(f"Zone {to_zone} not found or inactive")

        # Look up fare rule
        fare_key = (from_zone, to_zone)
        if fare_key not in self._fare_rules_cache:
            raise FareCalculationError(
                f"No fare rule found for Zone {from_zone} to Zone {to_zone}"
            )

        return self._fare_rules_cache[fare_key]

    def calculate_journey_fare(self, journey_input: JourneyInput) -> Dict:
        """
        Calculate fare for a single journey.
        
        Args:
            journey_input: Journey input data
            
        Returns:
            Dictionary with journey details and calculated fare
        """
        try:
            fare_amount = self.get_fare_for_zones(
                journey_input.from_zone, 
                journey_input.to_zone
            )
            
            return {
                "from_zone": journey_input.from_zone,
                "to_zone": journey_input.to_zone,
                "fare_amount": fare_amount,
                "is_same_zone": journey_input.from_zone == journey_input.to_zone,
            }
        except FareCalculationError as e:
            logger.error(f"Fare calculation error: {e}")
            raise

    def calculate_daily_fare(self, journeys: List[JourneyInput]) -> Dict:
        """
        Calculate total fare for a list of daily journeys.
        
        Args:
            journeys: List of journey inputs
            
        Returns:
            Dictionary with journey details and total fare
        """
        if not journeys:
            return {
                "journeys": [],
                "total_fare": Decimal("0.00"),
                "journey_count": 0,
            }

        if len(journeys) > 20:
            raise ValidationError("Maximum 20 journeys allowed per day")

        calculated_journeys = []
        total_fare = Decimal("0.00")

        for i, journey in enumerate(journeys):
            try:
                journey_result = self.calculate_journey_fare(journey)
                journey_result["journey_number"] = i + 1
                calculated_journeys.append(journey_result)
                total_fare += journey_result["fare_amount"]
            except FareCalculationError as e:
                logger.error(f"Error calculating fare for journey {i+1}: {e}")
                raise ValidationError(f"Journey {i+1}: {str(e)}")

        return {
            "journeys": calculated_journeys,
            "total_fare": total_fare,
            "journey_count": len(calculated_journeys),
        }

    def get_fare_matrix(self) -> Dict[str, Dict[str, Decimal]]:
        """
        Get complete fare matrix for all zone combinations.
        
        Returns:
            Nested dictionary with fare amounts for all zone combinations
        """
        self._ensure_caches_loaded()
        
        fare_matrix = {}
        for from_zone_num in sorted(self._zones_cache.keys()):
            fare_matrix[f"Zone {from_zone_num}"] = {}
            for to_zone_num in sorted(self._zones_cache.keys()):
                try:
                    fare = self.get_fare_for_zones(from_zone_num, to_zone_num)
                    fare_matrix[f"Zone {from_zone_num}"][f"Zone {to_zone_num}"] = fare
                except FareCalculationError:
                    fare_matrix[f"Zone {from_zone_num}"][f"Zone {to_zone_num}"] = None
        
        return fare_matrix

    def validate_journey_input(self, journey_input: JourneyInput) -> None:
        """
        Validate journey input data.
        
        Args:
            journey_input: Journey input to validate
            
        Raises:
            ValidationError: If validation fails
        """
        self._ensure_caches_loaded()
        
        # Check if zones exist and are active
        if journey_input.from_zone not in self._zones_cache:
            raise ValidationError(f"Origin zone {journey_input.from_zone} does not exist or is inactive")
        
        if journey_input.to_zone not in self._zones_cache:
            raise ValidationError(f"Destination zone {journey_input.to_zone} does not exist or is inactive")
        
        # Check if fare rule exists
        try:
            self.get_fare_for_zones(journey_input.from_zone, journey_input.to_zone)
        except FareCalculationError as e:
            raise ValidationError(str(e))

    def clear_cache(self) -> None:
        """Clear all internal caches."""
        self._fare_rules_cache.clear()
        self._zones_cache.clear()
        self._stations_cache.clear()
        logger.info("Cleared all fare service caches")

    @transaction.atomic
    def create_journey_record(
        self, 
        from_station_id: int, 
        to_station_id: int, 
        card_number: str,
        **kwargs
    ) -> Journey:
        """
        Create a journey record with calculated fare.
        
        Args:
            from_station_id: Origin station ID
            to_station_id: Destination station ID
            card_number: PearlCard number
            **kwargs: Additional journey data
            
        Returns:
            Created Journey instance
        """
        self._ensure_caches_loaded()
        
        # Get stations
        if from_station_id not in self._stations_cache:
            raise ValidationError(f"Origin station {from_station_id} not found or inactive")
        if to_station_id not in self._stations_cache:
            raise ValidationError(f"Destination station {to_station_id} not found or inactive")
        
        from_station = self._stations_cache[from_station_id]
        to_station = self._stations_cache[to_station_id]
        
        # Calculate fare
        fare_amount = self.get_fare_for_zones(
            from_station.zone.number, 
            to_station.zone.number
        )
        
        # Create journey
        journey = Journey.objects.create(
            from_station=from_station,
            to_station=to_station,
            fare_amount=fare_amount,
            card_number=card_number,
            **kwargs
        )
        
        logger.info(f"Created journey record: {journey}")
        return journey

    def get_daily_journeys_summary(self, card_number: str, date) -> Dict:
        """
        Get summary of all journeys for a card on a specific date.
        
        Args:
            card_number: PearlCard number
            date: Journey date
            
        Returns:
            Dictionary with journey summary
        """
        journeys = Journey.objects.filter(
            card_number=card_number,
            journey_date=date
        ).select_related('from_station__zone', 'to_station__zone').order_by('journey_time')
        
        total_fare = sum(journey.fare_amount for journey in journeys)
        
        return {
            "date": date,
            "card_number": card_number,
            "journeys": list(journeys),
            "total_fare": total_fare,
            "journey_count": len(journeys),
        }
