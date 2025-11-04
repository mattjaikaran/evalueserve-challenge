"""Management command to seed essential data for quick setup."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from pearlcard.models import FareRule, Station, Zone

User = get_user_model()


class Command(BaseCommand):
    """Seed essential data for quick development setup."""

    help = "Seed essential data (users, zones, stations, fare rules) for quick setup"

    def add_arguments(self, parser):
        """Add command arguments."""
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        """Handle the command execution."""
        if options['clear']:
            self.stdout.write("🗑️  Clearing existing data...")
            self.clear_data()

        self.stdout.write("👥 Creating essential users...")
        self.create_essential_users()

        self.stdout.write("🏢 Creating zones...")
        zones = self.create_zones()

        self.stdout.write("💰 Creating fare rules...")
        self.create_fare_rules(zones)

        self.stdout.write("🚇 Creating essential stations...")
        self.create_essential_stations(zones)

        self.display_summary()

    def clear_data(self):
        """Clear existing data except superusers."""
        Station.objects.all().delete()
        FareRule.objects.all().delete()
        Zone.objects.all().delete()
        User.objects.filter(is_superuser=False).delete()
        self.stdout.write("  ✅ Cleared existing data")

    def create_essential_users(self):
        """Create essential users for testing."""
        # Admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@pearlcard.com',
                'first_name': 'System',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(f"  ✅ Created admin user: {admin_user.username}")

        # Test user
        test_user, created = User.objects.get_or_create(
            username='testuser',
            defaults={
                'email': 'test@example.com',
                'first_name': 'Test',
                'last_name': 'User',
                'is_staff': False,
                'is_superuser': False,
            }
        )
        if created:
            test_user.set_password('test123')
            test_user.save()
            self.stdout.write(f"  ✅ Created test user: {test_user.username}")

    def create_zones(self):
        """Create the three zones."""
        zones_data = [
            {"number": 1, "name": "Zone 1", "description": "Central zone"},
            {"number": 2, "name": "Zone 2", "description": "Zone surrounding Zone 1"},
            {"number": 3, "name": "Zone 3", "description": "Zone surrounding Zone 2"},
        ]

        zones = {}
        for zone_data in zones_data:
            zone, created = Zone.objects.get_or_create(
                number=zone_data["number"],
                defaults={
                    "name": zone_data["name"],
                    "description": zone_data["description"],
                    "is_active": True,
                }
            )
            zones[zone.number] = zone
            status = "✅ Created" if created else "ℹ️  Already exists"
            self.stdout.write(f"  {status}: {zone}")

        return zones

    def create_fare_rules(self, zones):
        """Create fare rules based on the problem statement."""
        fare_rules_data = [
            (1, 1, "40.00"),  # Zone 1 to Zone 1
            (1, 2, "55.00"),  # Zone 1 to Zone 2
            (2, 1, "55.00"),  # Zone 2 to Zone 1
            (1, 3, "65.00"),  # Zone 1 to Zone 3
            (3, 1, "65.00"),  # Zone 3 to Zone 1
            (2, 2, "35.00"),  # Zone 2 to Zone 2
            (2, 3, "45.00"),  # Zone 2 to Zone 3
            (3, 2, "45.00"),  # Zone 3 to Zone 2
            (3, 3, "30.00"),  # Zone 3 to Zone 3
        ]

        for from_zone_num, to_zone_num, fare_amount in fare_rules_data:
            fare_rule, created = FareRule.objects.get_or_create(
                from_zone=zones[from_zone_num],
                to_zone=zones[to_zone_num],
                defaults={
                    "fare_amount": Decimal(fare_amount),
                    "is_active": True,
                }
            )
            status = "✅ Created" if created else "ℹ️  Already exists"
            self.stdout.write(f"  {status}: {fare_rule}")

    def create_essential_stations(self, zones):
        """Create essential stations for testing."""
        stations_data = [
            # Zone 1 stations
            {"name": "Central Station", "code": "Z1S01", "zone": 1},
            {"name": "City Hall", "code": "Z1S02", "zone": 1},
            {"name": "Downtown", "code": "Z1S03", "zone": 1},

            # Zone 2 stations
            {"name": "Residential Park", "code": "Z2S01", "zone": 2},
            {"name": "Hospital", "code": "Z2S02", "zone": 2},
            {"name": "Shopping Center", "code": "Z2S03", "zone": 2},

            # Zone 3 stations
            {"name": "Airport", "code": "Z3S01", "zone": 3},
            {"name": "Tech Park", "code": "Z3S02", "zone": 3},
            {"name": "Suburban Mall", "code": "Z3S03", "zone": 3},
        ]

        for station_data in stations_data:
            station, created = Station.objects.get_or_create(
                code=station_data["code"],
                defaults={
                    "name": station_data["name"],
                    "zone": zones[station_data["zone"]],
                    "address": f"{station_data['name']} Address",
                    "is_active": True,
                }
            )
            status = "✅ Created" if created else "ℹ️  Already exists"
            self.stdout.write(f"  {status}: {station}")

    def display_summary(self):
        """Display setup summary."""
        self.stdout.write("\n" + "="*50)
        self.stdout.write("🎉 ESSENTIAL DATA SETUP COMPLETE!")
        self.stdout.write("="*50)
        self.stdout.write(f"👥 Users: {User.objects.count()}")
        self.stdout.write(f"🏢 Zones: {Zone.objects.count()}")
        self.stdout.write(f"🚇 Stations: {Station.objects.count()}")
        self.stdout.write(f"💰 Fare Rules: {FareRule.objects.count()}")
        self.stdout.write("="*50)

        self.stdout.write("\n🔑 LOGIN CREDENTIALS:")
        self.stdout.write("Admin: admin / admin123")
        self.stdout.write("Test User: testuser / test123")
        self.stdout.write("\n🚀 Ready for API testing!")
