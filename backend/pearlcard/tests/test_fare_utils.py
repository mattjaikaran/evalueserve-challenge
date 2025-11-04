"""Tests for fare calculation utilities."""

from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase

from pearlcard.models import FareRule, Station, Zone
from pearlcard.utils.fare_utils import FareUtils


class TestFareUtils(TestCase):
    """Test cases for fare utilities."""

    def setUp(self):
        """Set up test data."""
        # Create zones
        self.zone1 = Zone.objects.create(number=1, name="Zone 1", is_active=True)
        self.zone2 = Zone.objects.create(number=2, name="Zone 2", is_active=True)
        self.zone3 = Zone.objects.create(number=3, name="Zone 3", is_active=True)
        self.inactive_zone = Zone.objects.create(number=4, name="Zone 4", is_active=False)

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
        self.inactive_station = Station.objects.create(
            name="Inactive Station", code="IS", zone=self.zone1, is_active=False
        )

        # Create fare rules
        self.fare_rule_1_1 = FareRule.objects.create(
            from_zone=self.zone1, to_zone=self.zone1, fare_amount=Decimal("40.00")
        )
        self.fare_rule_1_2 = FareRule.objects.create(
            from_zone=self.zone1, to_zone=self.zone2, fare_amount=Decimal("55.00")
        )
        self.fare_rule_2_3 = FareRule.objects.create(
            from_zone=self.zone2, to_zone=self.zone3, fare_amount=Decimal("45.00")
        )

        # Initialize FareUtils instance
        self.fare_utils = FareUtils()

    def test_validate_zone_number_valid(self):
        """Test zone number validation with valid zones."""
        self.assertTrue(self.fare_utils.validate_zone_number(1))
        self.assertTrue(self.fare_utils.validate_zone_number(2))
        self.assertTrue(self.fare_utils.validate_zone_number(3))

    def test_validate_zone_number_invalid(self):
        """Test zone number validation with invalid zones."""
        self.assertFalse(self.fare_utils.validate_zone_number(4))  # Inactive zone
        self.assertFalse(self.fare_utils.validate_zone_number(5))  # Non-existent zone

    def test_validate_station_id_valid(self):
        """Test station ID validation with valid stations."""
        self.assertTrue(self.fare_utils.validate_station_id(self.station1a.id))
        self.assertTrue(self.fare_utils.validate_station_id(self.station2a.id))

    def test_validate_station_id_invalid(self):
        """Test station ID validation with invalid stations."""
        self.assertFalse(self.fare_utils.validate_station_id(self.inactive_station.id))  # Inactive station
        self.assertFalse(self.fare_utils.validate_station_id(9999))  # Non-existent station

    def test_get_zone_by_number(self):
        """Test getting zone by number."""
        zone = self.fare_utils.get_zone_by_number(1)
        self.assertEqual(zone, self.zone1)

        zone = self.fare_utils.get_zone_by_number(4)  # Inactive zone
        self.assertIsNone(zone)

        zone = self.fare_utils.get_zone_by_number(5)  # Non-existent zone
        self.assertIsNone(zone)

    def test_get_fare_rule(self):
        """Test getting fare rule by zone combination."""
        rule = self.fare_utils.get_fare_rule(1, 1)
        self.assertEqual(rule, self.fare_rule_1_1)

        rule = self.fare_utils.get_fare_rule(1, 2)
        self.assertEqual(rule, self.fare_rule_1_2)

        rule = self.fare_utils.get_fare_rule(1, 3)  # Non-existent rule
        self.assertIsNone(rule)

    def test_calculate_fare_amount(self):
        """Test fare amount calculation."""
        fare = self.fare_utils.calculate_fare_amount(1, 1)
        self.assertEqual(fare, Decimal("40.00"))

        fare = self.fare_utils.calculate_fare_amount(1, 2)
        self.assertEqual(fare, Decimal("55.00"))

        with self.assertRaises(ValidationError):
            self.fare_utils.calculate_fare_amount(1, 3)  # No fare rule exists

    def test_format_fare_amount(self):
        """Test fare amount formatting."""
        formatted = self.fare_utils.format_fare_amount(Decimal("40.00"))
        self.assertEqual(formatted, "$40.00")

        formatted = self.fare_utils.format_fare_amount(Decimal("55.50"))
        self.assertEqual(formatted, "$55.50")

    def test_get_all_active_zones(self):
        """Test getting all active zones."""
        zones = self.fare_utils.get_all_active_zones()
        self.assertEqual(len(zones), 3)
        self.assertIn(self.zone1, zones)
        self.assertIn(self.zone2, zones)
        self.assertIn(self.zone3, zones)
        self.assertNotIn(self.inactive_zone, zones)

    def test_get_all_active_stations(self):
        """Test getting all active stations."""
        stations = self.fare_utils.get_all_active_stations()
        self.assertEqual(len(stations), 3)
        self.assertIn(self.station1a, stations)
        self.assertIn(self.station1b, stations)
        self.assertIn(self.station2a, stations)
        self.assertNotIn(self.inactive_station, stations)

    def test_get_stations_by_zone(self):
        """Test getting stations by zone."""
        stations = self.fare_utils.get_stations_by_zone(1)
        self.assertEqual(len(stations), 2)
        self.assertIn(self.station1a, stations)
        self.assertIn(self.station1b, stations)

        stations = self.fare_utils.get_stations_by_zone(2)
        self.assertEqual(len(stations), 1)
        self.assertIn(self.station2a, stations)

        stations = self.fare_utils.get_stations_by_zone(3)
        self.assertEqual(len(stations), 0)

    def test_validate_journey_data_valid(self):
        """Test journey data validation with valid data."""
        errors = self.fare_utils.validate_journey_data(1, 2)
        self.assertEqual(errors, {})

    def test_validate_journey_data_invalid_zones(self):
        """Test journey data validation with invalid zones."""
        errors = self.fare_utils.validate_journey_data(1, 4)  # Zone 4 is inactive
        self.assertIn('to_zone', errors)

        errors = self.fare_utils.validate_journey_data(5, 1)  # Zone 5 doesn't exist
        self.assertIn('from_zone', errors)

    def test_validate_journey_data_no_fare_rule(self):
        """Test journey data validation with no fare rule."""
        errors = self.fare_utils.validate_journey_data(1, 3)  # No fare rule exists
        self.assertIn('fare_rule', errors)

    def test_generate_card_number(self):
        """Test card number generation."""
        card_number = self.fare_utils.generate_card_number()

        # Check format: XXXX-XXXX-XXXX
        self.assertEqual(len(card_number), 14)  # 12 chars + 2 hyphens
        self.assertEqual(card_number[4], '-')
        self.assertEqual(card_number[9], '-')

        # Check uniqueness
        card_number2 = self.fare_utils.generate_card_number()
        self.assertNotEqual(card_number, card_number2)

    def test_is_same_zone_journey(self):
        """Test same zone journey detection."""
        self.assertTrue(self.fare_utils.is_same_zone_journey(1, 1))
        self.assertTrue(self.fare_utils.is_same_zone_journey(2, 2))
        self.assertFalse(self.fare_utils.is_same_zone_journey(1, 2))
        self.assertFalse(self.fare_utils.is_same_zone_journey(2, 3))

    def test_get_journey_distance_category(self):
        """Test journey distance categorization."""
        self.assertEqual(self.fare_utils.get_journey_distance_category(1, 1), "same_zone")
        self.assertEqual(self.fare_utils.get_journey_distance_category(1, 2), "adjacent_zones")
        self.assertEqual(self.fare_utils.get_journey_distance_category(2, 1), "adjacent_zones")
        self.assertEqual(self.fare_utils.get_journey_distance_category(1, 3), "two_zones_apart")
        self.assertEqual(self.fare_utils.get_journey_distance_category(3, 1), "two_zones_apart")

    def test_validate_daily_journey_limit_valid(self):
        """Test daily journey limit validation with valid count."""
        # Should not raise exception
        self.fare_utils.validate_daily_journey_limit(1)
        self.fare_utils.validate_daily_journey_limit(10)
        self.fare_utils.validate_daily_journey_limit(20)

    def test_validate_daily_journey_limit_invalid(self):
        """Test daily journey limit validation with invalid count."""
        with self.assertRaises(ValidationError):
            self.fare_utils.validate_daily_journey_limit(21)

        with self.assertRaises(ValidationError):
            self.fare_utils.validate_daily_journey_limit(25)

    def test_get_fare_breakdown(self):
        """Test fare breakdown generation."""
        breakdown = self.fare_utils.get_fare_breakdown(1, 2)

        self.assertEqual(breakdown["base_fare"], Decimal("55.00"))
        self.assertEqual(breakdown["peak_multiplier"], Decimal("1.0"))
        self.assertEqual(breakdown["final_fare"], Decimal("55.00"))
        self.assertFalse(breakdown["is_same_zone"])
        self.assertEqual(breakdown["distance_category"], "adjacent_zones")
        self.assertEqual(breakdown["formatted_fare"], "$55.00")

    def test_bulk_validate_journeys_all_valid(self):
        """Test bulk journey validation with all valid journeys."""
        journeys_data = [
            {"from_zone": 1, "to_zone": 1},
            {"from_zone": 1, "to_zone": 2},
            {"from_zone": 2, "to_zone": 3},
        ]

        results = self.fare_utils.bulk_validate_journeys(journeys_data)

        self.assertEqual(len(results), 3)
        for result in results:
            self.assertTrue(result["is_valid"])
            self.assertEqual(result["errors"], {})

    def test_bulk_validate_journeys_some_invalid(self):
        """Test bulk journey validation with some invalid journeys."""
        journeys_data = [
            {"from_zone": 1, "to_zone": 1},  # Valid
            {"from_zone": 1, "to_zone": 4},  # Invalid - zone 4 inactive
            {"from_zone": 1, "to_zone": 3},  # Invalid - no fare rule
        ]

        results = self.fare_utils.bulk_validate_journeys(journeys_data)

        self.assertEqual(len(results), 3)
        self.assertTrue(results[0]["is_valid"])
        self.assertFalse(results[1]["is_valid"])
        self.assertFalse(results[2]["is_valid"])

    def test_bulk_validate_journeys_missing_data(self):
        """Test bulk journey validation with missing data."""
        journeys_data = [
            {"from_zone": 1},  # Missing to_zone
            {"to_zone": 2},    # Missing from_zone
            {},                # Missing both
        ]

        results = self.fare_utils.bulk_validate_journeys(journeys_data)

        self.assertEqual(len(results), 3)
        for result in results:
            self.assertFalse(result["is_valid"])
            self.assertIn("missing_data", result["errors"])

    def test_calculate_journey_duration(self):
        """Test journey duration calculation."""
        from datetime import datetime, timedelta

        tap_in = datetime(2023, 1, 1, 9, 0, 0)
        tap_out = datetime(2023, 1, 1, 9, 30, 0)

        duration = self.fare_utils.calculate_journey_duration(tap_in, tap_out)
        self.assertEqual(duration, 30)  # 30 minutes

        # Test with None values
        duration = self.fare_utils.calculate_journey_duration(None, tap_out)
        self.assertIsNone(duration)

        duration = self.fare_utils.calculate_journey_duration(tap_in, None)
        self.assertIsNone(duration)

    def test_get_peak_hour_multiplier(self):
        """Test peak hour multiplier (placeholder implementation)."""
        from datetime import time

        # Currently always returns 1.0
        multiplier = self.fare_utils.get_peak_hour_multiplier(time(9, 0))
        self.assertEqual(multiplier, Decimal("1.0"))

        multiplier = self.fare_utils.get_peak_hour_multiplier(time(17, 30))
        self.assertEqual(multiplier, Decimal("1.0"))
