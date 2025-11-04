"""Tests for JourneyController."""

from decimal import Decimal
from django.test import TestCase
from ninja_extra.testing import TestClient

from pearlcard.controllers.journey_controller import JourneyController
from pearlcard.models import FareRule, Journey, Station, Zone


class TestJourneyController(TestCase):
    """Test cases for JourneyController."""

    def setUp(self):
        """Set up test data."""
        # Create zones
        self.zone1 = Zone.objects.create(number=1, name="Zone 1", is_active=True)
        self.zone2 = Zone.objects.create(number=2, name="Zone 2", is_active=True)

        # Create stations
        self.station1 = Station.objects.create(
            name="Station 1", code="S1", zone=self.zone1, is_active=True
        )
        self.station2 = Station.objects.create(
            name="Station 2", code="S2", zone=self.zone2, is_active=True
        )

        # Create fare rule
        FareRule.objects.create(
            from_zone=self.zone1, to_zone=self.zone2, fare_amount=Decimal("55.00")
        )

        self.client = TestClient(JourneyController)

    def test_create_journey(self):
        """Test journey creation."""
        from datetime import date, time

        payload = {
            "from_station_id": self.station1.id,
            "to_station_id": self.station2.id,
            "journey_date": date.today().isoformat(),
            "journey_time": time(9, 30).isoformat(),
            "card_number": "TEST-CARD-001"
        }

        response = self.client.post("/", json=payload)

        self.assertEqual(response.status_code, 201)
        data = response.json()

        self.assertEqual(data["from_station_id"], self.station1.id)
        self.assertEqual(data["to_station_id"], self.station2.id)
        self.assertEqual(data["card_number"], "TEST-CARD-001")
        self.assertEqual(float(data["fare_amount"]), 55.00)

    def test_create_journey_invalid_station(self):
        """Test journey creation with invalid station."""
        from datetime import date, time

        payload = {
            "from_station_id": 9999,  # Non-existent station
            "to_station_id": self.station2.id,
            "journey_date": date.today().isoformat(),
            "journey_time": time(9, 30).isoformat(),
            "card_number": "TEST-CARD-001"
        }

        response = self.client.post("/", json=payload)

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_get_journey(self):
        """Test getting a specific journey."""
        from datetime import date, time

        # Create a journey first
        journey = Journey.objects.create(
            from_station=self.station1,
            to_station=self.station2,
            journey_date=date.today(),
            journey_time=time(9, 30),
            card_number="TEST-CARD-001",
            fare_amount=Decimal("55.00")
        )

        response = self.client.get(f"/{journey.id}")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["id"], journey.id)
        self.assertEqual(data["card_number"], "TEST-CARD-001")
        self.assertEqual(float(data["fare_amount"]), 55.00)

    def test_get_journey_not_found(self):
        """Test getting a non-existent journey."""
        response = self.client.get("/9999")

        self.assertEqual(response.status_code, 404)

    def test_list_journeys(self):
        """Test listing journeys."""
        from datetime import date, time

        # Create some journeys
        Journey.objects.create(
            from_station=self.station1,
            to_station=self.station2,
            journey_date=date.today(),
            journey_time=time(9, 30),
            card_number="TEST-CARD-001",
            fare_amount=Decimal("55.00")
        )
        Journey.objects.create(
            from_station=self.station2,
            to_station=self.station1,
            journey_date=date.today(),
            journey_time=time(17, 30),
            card_number="TEST-CARD-001",
            fare_amount=Decimal("55.00")
        )

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 2)

    def test_list_journeys_filtered_by_card(self):
        """Test listing journeys filtered by card number."""
        from datetime import date, time

        # Create journeys for different cards
        Journey.objects.create(
            from_station=self.station1,
            to_station=self.station2,
            journey_date=date.today(),
            journey_time=time(9, 30),
            card_number="CARD-001",
            fare_amount=Decimal("55.00")
        )
        Journey.objects.create(
            from_station=self.station2,
            to_station=self.station1,
            journey_date=date.today(),
            journey_time=time(17, 30),
            card_number="CARD-002",
            fare_amount=Decimal("55.00")
        )

        response = self.client.get("/?card_number=CARD-001")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["card_number"], "CARD-001")

    def test_get_daily_summary(self):
        """Test getting daily journey summary."""
        from datetime import date, time

        # Create journeys for a specific date and card
        test_date = date.today()
        Journey.objects.create(
            from_station=self.station1,
            to_station=self.station2,
            journey_date=test_date,
            journey_time=time(9, 30),
            card_number="TEST-CARD-001",
            fare_amount=Decimal("55.00")
        )
        Journey.objects.create(
            from_station=self.station2,
            to_station=self.station1,
            journey_date=test_date,
            journey_time=time(17, 30),
            card_number="TEST-CARD-001",
            fare_amount=Decimal("55.00")
        )

        response = self.client.get(f"/daily/TEST-CARD-001/{test_date.isoformat()}")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["card_number"], "TEST-CARD-001")
        self.assertEqual(data["journey_count"], 2)
        self.assertEqual(float(data["total_fare"]), 110.00)
        self.assertEqual(len(data["journeys"]), 2)

    def test_get_daily_summary_no_journeys(self):
        """Test getting daily summary with no journeys."""
        from datetime import date

        response = self.client.get(f"/daily/NONEXISTENT-CARD/{date.today().isoformat()}")

        self.assertEqual(response.status_code, 404)
        self.assertIn("error", response.json())

    def test_delete_journey(self):
        """Test journey deletion."""
        from datetime import date, time

        # Create a journey first
        journey = Journey.objects.create(
            from_station=self.station1,
            to_station=self.station2,
            journey_date=date.today(),
            journey_time=time(9, 30),
            card_number="TEST-CARD-001",
            fare_amount=Decimal("55.00")
        )

        response = self.client.delete(f"/{journey.id}")

        self.assertEqual(response.status_code, 204)

        # Verify journey is deleted
        self.assertFalse(Journey.objects.filter(id=journey.id).exists())

    def test_delete_journey_not_found(self):
        """Test deleting a non-existent journey."""
        response = self.client.delete("/9999")

        self.assertEqual(response.status_code, 404)

    def test_get_stations(self):
        """Test getting all stations."""
        response = self.client.get("/stations")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 2)

        # Check station structure
        station = data[0]
        self.assertIn("id", station)
        self.assertIn("name", station)
        self.assertIn("code", station)
        self.assertIn("zone_number", station)

    def test_get_card_stats(self):
        """Test getting card statistics."""
        from datetime import date, time

        # Create some journeys
        Journey.objects.create(
            from_station=self.station1,
            to_station=self.station2,
            journey_date=date.today(),
            journey_time=time(9, 30),
            card_number="TEST-CARD-001",
            fare_amount=Decimal("55.00")
        )
        Journey.objects.create(
            from_station=self.station2,
            to_station=self.station1,
            journey_date=date.today(),
            journey_time=time(17, 30),
            card_number="TEST-CARD-001",
            fare_amount=Decimal("55.00")
        )

        response = self.client.get("/stats/TEST-CARD-001")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["card_number"], "TEST-CARD-001")
        self.assertEqual(data["total_journeys"], 2)
        self.assertEqual(float(data["total_fare"]), 110.00)
        self.assertIn("most_used_stations", data)
        self.assertIn("most_used_zones", data)
