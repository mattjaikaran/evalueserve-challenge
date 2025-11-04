import logging
from datetime import date
from typing import List

from django.core.exceptions import ValidationError
from ninja_extra import api_controller, http_get, http_post

from api.decorators import handle_exceptions, log_api_call
from pearlcard.models import FareRule
from pearlcard.schemas.fare_rule_schema import FareRuleResponse
from pearlcard.schemas.journey_schema import (
    FareCalculationRequest,
    FareCalculationResponse,
)
from pearlcard.services.fare_service import FareService
from pearlcard.utils.fare_utils import fare_utils

logger = logging.getLogger(__name__)


@api_controller("/pearlcard/fare", tags=["PearlCard Fare"])
class FareController:
    """Controller for fare calculation operations."""

    def __init__(self):
        """Initialize the fare controller."""
        self.fare_service = FareService()

    @http_post("/calculate", response={200: FareCalculationResponse, 400: dict})
    @handle_exceptions()
    @log_api_call(include_payload=True)
    def calculate_daily_fare(self, request_data: FareCalculationRequest):
        """
        Calculate total fare for daily journeys.

        This is the main API endpoint that accepts a list of journeys
        and returns the fare for each trip plus the total daily fare.
        """
        # Validate journey count
        fare_utils.validate_daily_journey_limit(len(request_data.journeys))

        # Validate each journey
        for i, journey in enumerate(request_data.journeys):
            try:
                self.fare_service.validate_journey_input(journey)
            except ValidationError as e:
                raise ValidationError(f"Journey {i+1}: {str(e)}")

        # Calculate fares
        result = self.fare_service.calculate_daily_fare(request_data.journeys)

        logger.info(
            f"Calculated fare for {result['journey_count']} journeys. "
            f"Total: ${result['total_fare']}"
        )

        return 200, FareCalculationResponse(**result)

    @http_get("/zones/{from_zone}/to/{to_zone}", response={200: dict, 400: dict})
    @handle_exceptions()
    @log_api_call()
    def get_zone_fare(self, from_zone: int, to_zone: int):
        """Get fare for specific zone combination."""
        fare_amount = self.fare_service.get_fare_for_zones(from_zone, to_zone)

        return 200, {
            "from_zone": from_zone,
            "to_zone": to_zone,
            "fare_amount": fare_amount,
            "is_same_zone": from_zone == to_zone,
            "formatted_fare": f"${fare_amount:.2f}",
        }

    @http_get("/matrix", response={200: dict})
    @handle_exceptions()
    @log_api_call()
    def get_fare_matrix(self):
        """Get complete fare matrix for all zone combinations."""
        fare_matrix = self.fare_service.get_fare_matrix()

        return 200, {
            "fare_matrix": fare_matrix,
            "zones": [zone.number for zone in fare_utils.get_all_active_zones()],
        }

    @http_get("/rules", response={200: List[FareRuleResponse]})
    @handle_exceptions()
    @log_api_call()
    def get_fare_rules(self):
        """Get all active fare rules."""
        fare_rules = FareRule.objects.filter(is_active=True).select_related(
            'from_zone', 'to_zone'
        ).order_by('from_zone__number', 'to_zone__number')

        return 200, [
            FareRuleResponse(
                id=rule.id,
                from_zone_id=rule.from_zone_id,
                to_zone_id=rule.to_zone_id,
                fare_amount=rule.fare_amount,
                is_active=rule.is_active,
                from_zone_number=rule.from_zone.number,
                to_zone_number=rule.to_zone.number,
                is_same_zone=rule.is_same_zone,
                created_at=rule.created_at,
                updated_at=rule.updated_at,
            )
            for rule in fare_rules
        ]

    @http_get("/zones", response={200: List[dict]})
    @handle_exceptions()
    @log_api_call()
    def get_zones(self):
        """Get all active zones."""
        zones = fare_utils.get_all_active_zones()

        return 200, [
            {
                "id": zone.id,
                "number": zone.number,
                "name": zone.name,
                "description": zone.description,
                "station_count": zone.stations.filter(is_active=True).count(),
            }
            for zone in zones
        ]

    @http_post("/validate", response={200: dict, 400: dict})
    @handle_exceptions()
    @log_api_call(include_payload=True)
    def validate_journeys(self, request_data: FareCalculationRequest):
        """Validate journey data without calculating fares."""
        validation_results = []

        for i, journey in enumerate(request_data.journeys):
            try:
                self.fare_service.validate_journey_input(journey)
                validation_results.append({
                    "journey_number": i + 1,
                    "is_valid": True,
                    "from_zone": journey.from_zone,
                    "to_zone": journey.to_zone,
                })
            except ValidationError as e:
                validation_results.append({
                    "journey_number": i + 1,
                    "is_valid": False,
                    "from_zone": journey.from_zone,
                    "to_zone": journey.to_zone,
                    "error": str(e),
                })

        all_valid = all(result["is_valid"] for result in validation_results)

        return 200, {
            "all_valid": all_valid,
            "journey_count": len(request_data.journeys),
            "validation_results": validation_results,
        }

    @http_post("/cache/clear", response={200: dict})
    @handle_exceptions()
    @log_api_call()
    def clear_cache(self):
        """Clear fare service cache (admin operation)."""
        self.fare_service.clear_cache()

        return 200, {
            "message": "Fare service cache cleared successfully",
            "timestamp": date.today().isoformat(),
        }
