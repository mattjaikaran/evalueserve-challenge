"""Journey management controller for PearlCard API."""

import logging
from datetime import date
from typing import List
from uuid import UUID

from django.core.exceptions import ValidationError
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from ninja_extra import api_controller, http_delete, http_get, http_post

from api.decorators import handle_exceptions, log_api_call
from api.pagination import paginated_response
from pearlcard.models import Journey
from pearlcard.schemas.journey_schema import (
    DailyJourneysSummary,
    JourneyCreate,
    JourneyResponse,
)
from pearlcard.services.fare_service import FareService
from pearlcard.utils.fare_utils import fare_utils

logger = logging.getLogger(__name__)


@api_controller("/pearlcard/journey", tags=["PearlCard Journey"])
class JourneyController:
    """Controller for journey management operations."""

    def __init__(self):
        """Initialize the journey controller."""
        self.fare_service = FareService()

    @http_post("/", response={201: JourneyResponse, 400: dict})
    @handle_exceptions()
    @log_api_call(include_payload=True)
    def create_journey(self, journey_data: JourneyCreate):
        """Create a new journey record."""
        # Validate stations exist
        if not fare_utils.validate_station_id(journey_data.from_station_id):
            raise ValidationError(f"Origin station {journey_data.from_station_id} not found or inactive")

        if not fare_utils.validate_station_id(journey_data.to_station_id):
            raise ValidationError(f"Destination station {journey_data.to_station_id} not found or inactive")

        # Create journey with calculated fare
        journey = self.fare_service.create_journey_record(
            from_station_id=journey_data.from_station_id,
            to_station_id=journey_data.to_station_id,
            card_number=journey_data.card_number,
            journey_date=journey_data.journey_date,
            journey_time=journey_data.journey_time,
        )

        # Prepare response
        response_data = JourneyResponse(
            id=journey.id,
            from_station_id=journey.from_station_id,
            to_station_id=journey.to_station_id,
            journey_date=journey.journey_date,
            journey_time=journey.journey_time,
            card_number=journey.card_number,
            fare_amount=journey.fare_amount,
            from_station_name=journey.from_station.name,
            to_station_name=journey.to_station.name,
            from_zone_number=journey.from_station.zone.number,
            to_zone_number=journey.to_station.zone.number,
            is_same_zone=journey.is_same_zone,
            tap_in_time=journey.tap_in_time,
            tap_out_time=journey.tap_out_time,
            created_at=journey.created_at,
            updated_at=journey.updated_at,
        )

        logger.info(f"Created journey: {journey}")
        return 201, response_data

    @http_get("/stations", response={200: List[dict]})
    @handle_exceptions()
    @log_api_call()
    def get_stations(self):
        """Get all active stations for journey creation."""
        stations = fare_utils.get_all_active_stations()

        return 200, [
            {
                "id": station.id,
                "name": station.name,
                "code": station.code,
                "zone_id": station.zone_id,
                "zone_number": station.zone.number,
                "zone_name": station.zone.name,
                "address": station.address,
            }
            for station in stations
        ]

    @http_get("/{journey_id}", response={200: JourneyResponse, 404: dict})
    @handle_exceptions()
    @log_api_call()
    def get_journey(self, journey_id: UUID):
        """Get a specific journey by ID."""
        journey = get_object_or_404(
            Journey.objects.select_related(
                'from_station__zone', 'to_station__zone'
            ),
            id=journey_id
        )

        response_data = JourneyResponse(
            id=journey.id,
            from_station_id=journey.from_station_id,
            to_station_id=journey.to_station_id,
            journey_date=journey.journey_date,
            journey_time=journey.journey_time,
            card_number=journey.card_number,
            fare_amount=journey.fare_amount,
            from_station_name=journey.from_station.name,
            to_station_name=journey.to_station.name,
            from_zone_number=journey.from_station.zone.number,
            to_zone_number=journey.to_station.zone.number,
            is_same_zone=journey.is_same_zone,
            tap_in_time=journey.tap_in_time,
            tap_out_time=journey.tap_out_time,
            created_at=journey.created_at,
            updated_at=journey.updated_at,
        )

        return 200, response_data

    @http_get("/", response={200: List[JourneyResponse]})
    @handle_exceptions()
    @log_api_call()
    @paginated_response()
    def list_journeys(self, card_number: str = None, date_from: date = None, date_to: date = None):
        """List journeys with optional filtering."""
        queryset = Journey.objects.select_related(
            'from_station__zone', 'to_station__zone'
        ).order_by('-journey_date', '-journey_time')

        # Apply filters
        if card_number:
            queryset = queryset.filter(card_number=card_number)

        if date_from:
            queryset = queryset.filter(journey_date__gte=date_from)

        if date_to:
            queryset = queryset.filter(journey_date__lte=date_to)

        return [
            JourneyResponse(
                id=journey.id,
                from_station_id=journey.from_station_id,
                to_station_id=journey.to_station_id,
                journey_date=journey.journey_date,
                journey_time=journey.journey_time,
                card_number=journey.card_number,
                fare_amount=journey.fare_amount,
                from_station_name=journey.from_station.name,
                to_station_name=journey.to_station.name,
                from_zone_number=journey.from_station.zone.number,
                to_zone_number=journey.to_station.zone.number,
                is_same_zone=journey.is_same_zone,
                tap_in_time=journey.tap_in_time,
                tap_out_time=journey.tap_out_time,
                created_at=journey.created_at,
                updated_at=journey.updated_at,
            )
            for journey in queryset
        ]

    @http_get("/daily/{card_number}/{journey_date}", response={200: DailyJourneysSummary, 404: dict})
    @handle_exceptions()
    @log_api_call()
    def get_daily_summary(self, card_number: str, journey_date: date):
        """Get daily journey summary for a specific card and date."""
        summary = self.fare_service.get_daily_journeys_summary(card_number, journey_date)

        if not summary["journeys"]:
            return 404, {"error": "No journeys found for the specified date and card"}

        # Convert journeys to response format
        journey_responses = [
            JourneyResponse(
                id=journey.id,
                from_station_id=journey.from_station_id,
                to_station_id=journey.to_station_id,
                journey_date=journey.journey_date,
                journey_time=journey.journey_time,
                card_number=journey.card_number,
                fare_amount=journey.fare_amount,
                from_station_name=journey.from_station.name,
                to_station_name=journey.to_station.name,
                from_zone_number=journey.from_station.zone.number,
                to_zone_number=journey.to_station.zone.number,
                is_same_zone=journey.is_same_zone,
                tap_in_time=journey.tap_in_time,
                tap_out_time=journey.tap_out_time,
                created_at=journey.created_at,
                updated_at=journey.updated_at,
            )
            for journey in summary["journeys"]
        ]

        response_data = DailyJourneysSummary(
            summary_date=summary["date"],
            card_number=summary["card_number"],
            journeys=journey_responses,
            total_fare=summary["total_fare"],
            journey_count=summary["journey_count"],
        )

        return 200, response_data

    @http_delete("/{journey_id}", response={204: None, 404: dict})
    @handle_exceptions()
    @log_api_call()
    def delete_journey(self, journey_id: UUID):
        """Delete a journey record."""
        journey = get_object_or_404(Journey, id=journey_id)
        journey.delete()

        logger.info(f"Deleted journey {journey_id}")
        return 204, None

    @http_get("/stats/{card_number}", response={200: dict})
    @handle_exceptions()
    @log_api_call()
    def get_card_stats(self, card_number: str, days: int = 30):
        """Get statistics for a specific card over the last N days."""
        from datetime import timedelta
        from django.utils import timezone

        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=days)

        journeys = Journey.objects.filter(
            card_number=card_number,
            journey_date__gte=start_date,
            journey_date__lte=end_date
        ).select_related('from_station__zone', 'to_station__zone')

        total_journeys = journeys.count()
        total_fare = journeys.aggregate(total=Sum('fare_amount'))['total'] or 0

        # Most used stations
        from collections import Counter
        station_usage = Counter()
        for journey in journeys:
            station_usage[journey.from_station.name] += 1
            station_usage[journey.to_station.name] += 1

        # Most used zones
        zone_usage = Counter()
        for journey in journeys:
            zone_usage[f"Zone {journey.from_station.zone.number}"] += 1
            zone_usage[f"Zone {journey.to_station.zone.number}"] += 1

        return 200, {
            "card_number": card_number,
            "period_days": days,
            "start_date": start_date,
            "end_date": end_date,
            "total_journeys": total_journeys,
            "total_fare": total_fare,
            "average_fare_per_journey": total_fare / total_journeys if total_journeys > 0 else 0,
            "most_used_stations": dict(station_usage.most_common(5)),
            "most_used_zones": dict(zone_usage.most_common(3)),
        }
