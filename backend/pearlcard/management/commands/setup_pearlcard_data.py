"""Management command to set up complete PearlCard system data."""

from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction

from pearlcard.models import FareRule, Station, Zone


class Command(BaseCommand):
    """Set up complete PearlCard system with zones, stations, and fare rules."""

    help = "Set up complete PearlCard system data including zones, stations, and fare rules"

    def add_arguments(self, parser):
        """Add command arguments."""
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before creating new data',
        )
        parser.add_argument(
            '--zones-only',
            action='store_true',
            help='Only create zones and fare rules, skip stations',
        )
        parser.add_argument(
            '--stations-per-zone',
            type=int,
            default=5,
            help='Number of stations to create per zone (default: 5)',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        """Handle the command execution."""
        if options['clear']:
            self.stdout.write("Clearing existing PearlCard data...")
            self.clear_existing_data()

        self.stdout.write("Creating zones...")
        zones = self.create_zones()

        self.stdout.write("Creating fare rules...")
        self.create_fare_rules(zones)

        if not options['zones_only']:
            self.stdout.write("Creating stations...")
            self.create_stations(zones, options['stations_per_zone'])

        self.stdout.write(
            self.style.SUCCESS("Successfully set up PearlCard system data!")
        )

    def clear_existing_data(self):
        """Clear existing PearlCard data."""
        Station.objects.all().delete()
        FareRule.objects.all().delete()
        Zone.objects.all().delete()
        self.stdout.write("Cleared existing data.")

    def create_zones(self):
        """Create the three zones as per the problem statement."""
        zones_data = [
            {"number": 1, "name": "Zone 1", "description": "Central zone of the metro system"},
            {"number": 2, "name": "Zone 2", "description": "Second zone surrounding Zone 1"},
            {"number": 3, "name": "Zone 3", "description": "Third zone surrounding Zone 2"},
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
            status = "Created" if created else "Updated"
            self.stdout.write(f"  {status} {zone}")

        return zones

    def create_fare_rules(self, zones):
        """Create fare rules based on the problem statement."""
        # Fare rules from the problem statement:
        # 1-1: 40, 1-2/2-1: 55, 1-3/3-1: 65
        # 2-2: 35, 2-3/3-2: 45, 3-3: 30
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
            status = "Created" if created else "Updated"
            self.stdout.write(f"  {status} {fare_rule}")

    def create_stations(self, zones, stations_per_zone):
        """Create sample stations for each zone."""
        station_names = {
            1: [
                "Central Station", "City Hall", "Main Square", "Downtown", "Business District",
                "Government Center", "Financial District", "Shopping Mall", "Convention Center", "University"
            ],
            2: [
                "Residential Park", "Community Center", "Hospital", "Sports Complex", "Library",
                "Museum", "Art Gallery", "Theater", "Market Place", "Industrial Area"
            ],
            3: [
                "Airport", "Suburban Mall", "Tech Park", "Residential Heights", "Green Valley",
                "Lakeside", "Mountain View", "Riverside", "Forest Park", "Outer Ring"
            ]
        }

        for zone_num, zone in zones.items():
            zone_station_names = station_names.get(zone_num, [])

            for i in range(min(stations_per_zone, len(zone_station_names))):
                station_name = zone_station_names[i]
                station_code = f"Z{zone_num}S{i+1:02d}"

                station, created = Station.objects.get_or_create(
                    code=station_code,
                    defaults={
                        "name": station_name,
                        "zone": zone,
                        "address": f"{station_name} Address, Zone {zone_num}",
                        "is_active": True,
                    }
                )
                status = "Created" if created else "Updated"
                self.stdout.write(f"  {status} {station}")

    def display_summary(self):
        """Display a summary of created data."""
        zones_count = Zone.objects.filter(is_active=True).count()
        stations_count = Station.objects.filter(is_active=True).count()
        fare_rules_count = FareRule.objects.filter(is_active=True).count()

        self.stdout.write("\n" + "="*50)
        self.stdout.write("PEARLCARD SYSTEM SUMMARY")
        self.stdout.write("="*50)
        self.stdout.write(f"Active Zones: {zones_count}")
        self.stdout.write(f"Active Stations: {stations_count}")
        self.stdout.write(f"Active Fare Rules: {fare_rules_count}")
        self.stdout.write("="*50)

        # Display fare matrix
        self.stdout.write("\nFARE MATRIX:")
        self.stdout.write("-"*30)
        zones = Zone.objects.filter(is_active=True).order_by('number')

        # Header
        header = "From\\To"
        for zone in zones:
            header += f"\tZ{zone.number}"
        self.stdout.write(header)

        # Rows
        for from_zone in zones:
            row = f"Z{from_zone.number}"
            for to_zone in zones:
                try:
                    fare_rule = FareRule.objects.get(
                        from_zone=from_zone,
                        to_zone=to_zone,
                        is_active=True
                    )
                    row += f"\t${fare_rule.fare_amount}"
                except FareRule.DoesNotExist:
                    row += "\t-"
            self.stdout.write(row)

        self.stdout.write("-"*30)
