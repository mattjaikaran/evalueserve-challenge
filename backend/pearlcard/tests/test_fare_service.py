"""Tests for fare calculation service."""

from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase

from pearlcard.models import FareRule, Journey, Station, Zone
from pearlcard.schemas.journey_schema import JourneyInput
from pearlcard.services.fare_service import FareCalculationError, FareService


class TestFareService(TestCase):
    """Test cases for FareService."""

    def setUp(self):
        """Set up test data."""
        # Create zones
        self.zone1 = Zone.objects.create(number=1, name="Zone 1", is_active=True)
        self.zone2 = Zone.objects.create(number=2, name="Zone 2", is_active=True)
        self.zone3 = Zone.objects.create(number=3, name="Zone 3", is_active=True)

        # Create stations
        self.station1a = Station.objects.create(
            name="Station 1A", code="S1A", zone=self.zone1, is_active=True
        )
        self.station1b = Station.objects.create(
            name="Station 1B", code="S1B", zone=self.zone1, is_active=True
        )
        self.station2a = Station.objects.create(
            name="Station 2A", code="S2A", zone=self.zone2, is_active=True
        )
        self.station3a = Station.objects.create(
            name="Station 3A", code="S3A", zone=self.zone3, is_active=True
        )

        # Create fare rules based on the problem statement
        self.fare_rules = [
            FareRule.objects.create(from_zone=self.zone1, to_zone=self.zone1, fare_amount=Decimal("40.00")),
            FareRule.objects.create(from_zone=self.zone1, to_zone=self.zone2, fare_amount=Decimal("55.00")),
            FareRule.objects.create(from_zone=self.zone2, to_zone=self.zone1, fare_amount=Decimal("55.00")),
            FareRule.objects.create(from_zone=self.zone1, to_zone=self.zone3, fare_amount=Decimal("65.00")),
            FareRule.objects.create(from_zone=self.zone3, to_zone=self.zone1, fare_amount=Decimal("65.00")),
            FareRule.objects.create(from_zone=self.zone2, to_zone=self.zone2, fare_amount=Decimal("35.00")),
            FareRule.objects.create(from_zone=self.zone2, to_zone=self.zone3, fare_amount=Decimal("45.00")),
            FareRule.objects.create(from_zone=self.zone3, to_zone=self.zone2, fare_amount=Decimal("45.00")),
            FareRule.objects.create(from_zone=self.zone3, to_zone=self.zone3, fare_amount=Decimal("30.00")),
        ]

        self.fare_service = FareService()

    def test_get_fare_for_zones_same_zone(self):
        """Test fare calculation for same zone journeys."""
        # Zone 1 to Zone 1
        fare = self.fare_service.get_fare_for_zones(1, 1)
        self.assertEqual(fare, Decimal("40.00"))

        # Zone 2 to Zone 2
        fare = self.fare_service.get_fare_for_zones(2, 2)
        self.assertEqual(fare, Decimal("35.00"))

        # Zone 3 to Zone 3
        fare = self.fare_service.get_fare_for_zones(3, 3)
        self.assertEqual(fare, Decimal("30.00"))

    def test_get_fare_for_zones_different_zones(self):
        """Test fare calculation for different zone journeys."""
        # Zone 1 to Zone 2
        fare = self.fare_service.get_fare_for_zones(1, 2)
        self.assertEqual(fare, Decimal("55.00"))

        # Zone 2 to Zone 1
        fare = self.fare_service.get_fare_for_zones(2, 1)
        self.assertEqual(fare, Decimal("55.00"))

        # Zone 1 to Zone 3
        fare = self.fare_service.get_fare_for_zones(1, 3)
        self.assertEqual(fare, Decimal("65.00"))

        # Zone 3 to Zone 1
        fare = self.fare_service.get_fare_for_zones(3, 1)
        self.assertEqual(fare, Decimal("65.00"))

        # Zone 2 to Zone 3
        fare = self.fare_service.get_fare_for_zones(2, 3)
        self.assertEqual(fare, Decimal("45.00"))

        # Zone 3 to Zone 2
        fare = self.fare_service.get_fare_for_zones(3, 2)
        self.assertEqual(fare, Decimal("45.00"))

    def test_get_fare_for_zones_invalid_zone(self):
        """Test fare calculation with invalid zones."""
        with self.assertRaises(FareCalculationError):
            self.fare_service.get_fare_for_zones(1, 4)  # Zone 4 doesn't exist

        with self.assertRaises(FareCalculationError):
            self.fare_service.get_fare_for_zones(0, 1)  # Zone 0 doesn't exist

    def test_calculate_journey_fare(self):
        """Test single journey fare calculation."""
        journey_input = JourneyInput(from_zone=1, to_zone=2)
        result = self.fare_service.calculate_journey_fare(journey_input)

        expected = {
            "from_zone": 1,
            "to_zone": 2,
            "fare_amount": Decimal("55.00"),
            "is_same_zone": False,
        }
        self.assertEqual(result, expected)

    def test_calculate_daily_fare_single_journey(self):
        """Test daily fare calculation with single journey."""
        journeys = [JourneyInput(from_zone=1, to_zone=2)]
        result = self.fare_service.calculate_daily_fare(journeys)

        self.assertEqual(result["journey_count"], 1)
        self.assertEqual(result["total_fare"], Decimal("55.00"))
        self.assertEqual(len(result["journeys"]), 1)
        self.assertEqual(result["journeys"][0]["fare_amount"], Decimal("55.00"))

    def test_calculate_daily_fare_multiple_journeys(self):
        """Test daily fare calculation with multiple journeys."""
        journeys = [
            JourneyInput(from_zone=1, to_zone=2),  # 55.00
            JourneyInput(from_zone=2, to_zone=3),  # 45.00
            JourneyInput(from_zone=3, to_zone=1),  # 65.00
        ]
        result = self.fare_service.calculate_daily_fare(journeys)

        self.assertEqual(result["journey_count"], 3)
        self.assertEqual(result["total_fare"], Decimal("165.00"))  # 55 + 45 + 65
        self.assertEqual(len(result["journeys"]), 3)

    def test_calculate_daily_fare_empty_list(self):
        """Test daily fare calculation with empty journey list."""
        result = self.fare_service.calculate_daily_fare([])

        self.assertEqual(result["journey_count"], 0)
        self.assertEqual(result["total_fare"], Decimal("0.00"))
        self.assertEqual(len(result["journeys"]), 0)

    def test_calculate_daily_fare_max_journeys(self):
        """Test daily fare calculation with maximum allowed journeys."""
        journeys = [JourneyInput(from_zone=1, to_zone=1) for _ in range(20)]
        result = self.fare_service.calculate_daily_fare(journeys)

        self.assertEqual(result["journey_count"], 20)
        self.assertEqual(result["total_fare"], Decimal("800.00"))  # 20 * 40.00

    def test_calculate_daily_fare_too_many_journeys(self):
        """Test daily fare calculation with too many journeys."""
        journeys = [JourneyInput(from_zone=1, to_zone=1) for _ in range(21)]

        with self.assertRaises(ValidationError):
            self.fare_service.calculate_daily_fare(journeys)

    def test_validate_journey_input_valid(self):
        """Test journey input validation with valid data."""
        journey_input = JourneyInput(from_zone=1, to_zone=2)
        # Should not raise any exception
        self.fare_service.validate_journey_input(journey_input)

    def test_validate_journey_input_invalid_zone(self):
        """Test journey input validation with invalid zones."""
        journey_input = JourneyInput(from_zone=1, to_zone=4)

        with self.assertRaises(ValidationError):
            self.fare_service.validate_journey_input(journey_input)

    def test_get_fare_matrix(self):
        """Test fare matrix generation."""
        fare_matrix = self.fare_service.get_fare_matrix()

        # Check structure
        self.assertIn("Zone 1", fare_matrix)
        self.assertIn("Zone 2", fare_matrix)
        self.assertIn("Zone 3", fare_matrix)

        # Check specific values
        self.assertEqual(fare_matrix["Zone 1"]["Zone 1"], Decimal("40.00"))
        self.assertEqual(fare_matrix["Zone 1"]["Zone 2"], Decimal("55.00"))
        self.assertEqual(fare_matrix["Zone 2"]["Zone 3"], Decimal("45.00"))

    def test_create_journey_record(self):
        """Test journey record creation with fare calculation."""
        journey = self.fare_service.create_journey_record(
            from_station_id=self.station1a.id,
            to_station_id=self.station2a.id,
            card_number="TEST-CARD-001"
        )

        self.assertEqual(journey.from_station, self.station1a)
        self.assertEqual(journey.to_station, self.station2a)
        self.assertEqual(journey.fare_amount, Decimal("55.00"))
        self.assertEqual(journey.card_number, "TEST-CARD-001")

    def test_create_journey_record_invalid_station(self):
        """Test journey record creation with invalid station."""
        with self.assertRaises(ValidationError):
            self.fare_service.create_journey_record(
                from_station_id=9999,  # Non-existent station
                to_station_id=self.station2a.id,
                card_number="TEST-CARD-001"
            )

    def test_get_daily_journeys_summary(self):
        """Test daily journeys summary."""
        from datetime import date

        # Create some journey records
        journey1 = Journey.objects.create(
            from_station=self.station1a,
            to_station=self.station2a,
            fare_amount=Decimal("55.00"),
            card_number="TEST-CARD-001",
            journey_date=date.today()
        )
        journey2 = Journey.objects.create(
            from_station=self.station2a,
            to_station=self.station1a,
            fare_amount=Decimal("55.00"),
            card_number="TEST-CARD-001",
            journey_date=date.today()
        )

        summary = self.fare_service.get_daily_journeys_summary("TEST-CARD-001", date.today())

        self.assertEqual(summary["journey_count"], 2)
        self.assertEqual(summary["total_fare"], Decimal("110.00"))
        self.assertEqual(summary["card_number"], "TEST-CARD-001")
        self.assertEqual(len(summary["journeys"]), 2)

    def test_cache_functionality(self):
        """Test cache loading and clearing."""
        # Clear cache first
        self.fare_service.clear_cache()

        # Load caches
        self.fare_service._ensure_caches_loaded()

        # Check caches are populated
        self.assertTrue(len(self.fare_service._fare_rules_cache) > 0)
        self.assertTrue(len(self.fare_service._zones_cache) > 0)
        self.assertTrue(len(self.fare_service._stations_cache) > 0)

        # Clear cache
        self.fare_service.clear_cache()

        # Check caches are empty
        self.assertEqual(len(self.fare_service._fare_rules_cache), 0)
        self.assertEqual(len(self.fare_service._zones_cache), 0)
        self.assertEqual(len(self.fare_service._stations_cache), 0)

    def test_inactive_zone_handling(self):
        """Test handling of inactive zones."""
        # Create inactive zone
        inactive_zone = Zone.objects.create(number=4, name="Zone 4", is_active=False)

        with self.assertRaises(FareCalculationError):
            self.fare_service.get_fare_for_zones(1, 4)

    def test_inactive_fare_rule_handling(self):
        """Test handling of inactive fare rules."""
        # Create inactive fare rule
        FareRule.objects.create(
            from_zone=self.zone1,
            to_zone=self.zone2,
            fare_amount=Decimal("100.00"),
            is_active=False
        )

        # Should still use the active rule
        fare = self.fare_service.get_fare_for_zones(1, 2)
        self.assertEqual(fare, Decimal("55.00"))  # Not 100.00
