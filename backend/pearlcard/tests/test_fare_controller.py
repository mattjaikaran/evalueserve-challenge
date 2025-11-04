"""Tests for FareController."""

from decimal import Decimal
from django.test import TestCase
from ninja_extra.testing import TestClient

from pearlcard.controllers.fare_controller import FareController
from pearlcard.models import FareRule, Zone


class TestFareController(TestCase):
    """Test cases for FareController."""

    def setUp(self):
        """Set up test data."""
        # Create zones
        self.zone1 = Zone.objects.create(number=1, name="Zone 1", is_active=True)
        self.zone2 = Zone.objects.create(number=2, name="Zone 2", is_active=True)
        self.zone3 = Zone.objects.create(number=3, name="Zone 3", is_active=True)

        # Create fare rules
        FareRule.objects.create(from_zone=self.zone1, to_zone=self.zone1, fare_amount=Decimal("40.00"))
        FareRule.objects.create(from_zone=self.zone1, to_zone=self.zone2, fare_amount=Decimal("55.00"))
        FareRule.objects.create(from_zone=self.zone2, to_zone=self.zone1, fare_amount=Decimal("55.00"))
        FareRule.objects.create(from_zone=self.zone2, to_zone=self.zone2, fare_amount=Decimal("35.00"))

        self.client = TestClient(FareController)

    def test_calculate_daily_fare_single_journey(self):
        """Test daily fare calculation with single journey."""
        payload = {
            "journeys": [
                {"from_zone": 1, "to_zone": 2}
            ]
        }

        response = self.client.post("/calculate", json=payload)

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["journey_count"], 1)
        self.assertEqual(float(data["total_fare"]), 55.00)
        self.assertEqual(len(data["journeys"]), 1)
        self.assertEqual(float(data["journeys"][0]["fare_amount"]), 55.00)

    def test_calculate_daily_fare_multiple_journeys(self):
        """Test daily fare calculation with multiple journeys."""
        payload = {
            "journeys": [
                {"from_zone": 1, "to_zone": 2},  # 55.00
                {"from_zone": 2, "to_zone": 1},  # 55.00
                {"from_zone": 1, "to_zone": 1},  # 40.00
            ]
        }

        response = self.client.post("/calculate", json=payload)

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["journey_count"], 3)
        self.assertEqual(float(data["total_fare"]), 150.00)  # 55 + 55 + 40

    def test_calculate_daily_fare_invalid_zone(self):
        """Test daily fare calculation with invalid zone."""
        payload = {
            "journeys": [
                {"from_zone": 1, "to_zone": 4}  # Zone 4 doesn't exist
            ]
        }

        response = self.client.post("/calculate", json=payload)

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_calculate_daily_fare_too_many_journeys(self):
        """Test daily fare calculation with too many journeys."""
        payload = {
            "journeys": [{"from_zone": 1, "to_zone": 1} for _ in range(21)]
        }

        response = self.client.post("/calculate", json=payload)

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_get_zone_fare(self):
        """Test getting fare for specific zone combination."""
        response = self.client.get("/zones/1/to/2")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["from_zone"], 1)
        self.assertEqual(data["to_zone"], 2)
        self.assertEqual(float(data["fare_amount"]), 55.00)
        self.assertFalse(data["is_same_zone"])

    def test_get_zone_fare_same_zone(self):
        """Test getting fare for same zone."""
        response = self.client.get("/zones/1/to/1")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["from_zone"], 1)
        self.assertEqual(data["to_zone"], 1)
        self.assertEqual(float(data["fare_amount"]), 40.00)
        self.assertTrue(data["is_same_zone"])

    def test_get_fare_matrix(self):
        """Test getting complete fare matrix."""
        response = self.client.get("/matrix")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertIn("fare_matrix", data)
        self.assertIn("zones", data)
        self.assertIn("Zone 1", data["fare_matrix"])
        self.assertIn("Zone 2", data["fare_matrix"])

    def test_get_fare_rules(self):
        """Test getting all fare rules."""
        response = self.client.get("/rules")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertIsInstance(data, list)
        self.assertTrue(len(data) > 0)

        # Check first rule structure
        rule = data[0]
        self.assertIn("id", rule)
        self.assertIn("from_zone_number", rule)
        self.assertIn("to_zone_number", rule)
        self.assertIn("fare_amount", rule)

    def test_get_zones(self):
        """Test getting all zones."""
        response = self.client.get("/zones")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 3)

        # Check zone structure
        zone = data[0]
        self.assertIn("id", zone)
        self.assertIn("number", zone)
        self.assertIn("name", zone)

    def test_validate_journeys_all_valid(self):
        """Test journey validation with all valid journeys."""
        payload = {
            "journeys": [
                {"from_zone": 1, "to_zone": 1},
                {"from_zone": 1, "to_zone": 2},
            ]
        }

        response = self.client.post("/validate", json=payload)

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertTrue(data["all_valid"])
        self.assertEqual(data["journey_count"], 2)

        for result in data["validation_results"]:
            self.assertTrue(result["is_valid"])

    def test_validate_journeys_some_invalid(self):
        """Test journey validation with some invalid journeys."""
        payload = {
            "journeys": [
                {"from_zone": 1, "to_zone": 1},  # Valid
                {"from_zone": 1, "to_zone": 4},  # Invalid - zone doesn't exist
            ]
        }

        response = self.client.post("/validate", json=payload)

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertFalse(data["all_valid"])
        self.assertEqual(data["journey_count"], 2)

        results = data["validation_results"]
        self.assertTrue(results[0]["is_valid"])
        self.assertFalse(results[1]["is_valid"])
        self.assertIn("error", results[1])

    def test_clear_cache(self):
        """Test cache clearing endpoint."""
        response = self.client.post("/cache/clear")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertIn("message", data)
        self.assertIn("timestamp", data)
