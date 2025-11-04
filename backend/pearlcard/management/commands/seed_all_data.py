"""Management command to seed complete system with test data including users."""

import random
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from faker import Faker

from pearlcard.models import FareRule, Journey, Station, Zone
from pearlcard.services.fare_service import FareService
from pearlcard.utils.fare_utils import FareUtils

User = get_user_model()
fake = Faker()


class Command(BaseCommand):
    """Seed complete system with test data including users, zones, stations, and journeys."""

    help = "Seed complete system with test data for development and testing"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fare_utils = FareUtils()

    def add_arguments(self, parser):
        """Add command arguments."""
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear all existing data before seeding',
        )
        parser.add_argument(
            '--users',
            type=int,
            default=10,
            help='Number of regular users to create (default: 10)',
        )
        parser.add_argument(
            '--stations-per-zone',
            type=int,
            default=8,
            help='Number of stations per zone (default: 8)',
        )
        parser.add_argument(
            '--cards-per-user',
            type=int,
            default=2,
            help='Number of cards per user (default: 2)',
        )
        parser.add_argument(
            '--journey-days',
            type=int,
            default=30,
            help='Number of days to generate journey history (default: 30)',
        )
        parser.add_argument(
            '--max-journeys-per-day',
            type=int,
            default=6,
            help='Maximum journeys per card per day (default: 6)',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        """Handle the command execution."""
        if options['clear']:
            self.stdout.write("🗑️  Clearing all existing data...")
            self.clear_all_data()

        self.stdout.write("👥 Creating users...")
        users = self.create_users(options['users'])

        self.stdout.write("🏢 Creating zones...")
        zones = self.create_zones()

        self.stdout.write("💰 Creating fare rules...")
        self.create_fare_rules(zones)

        self.stdout.write("🚇 Creating stations...")
        stations = self.create_stations(zones, options['stations_per_zone'])

        self.stdout.write("💳 Creating PearlCards...")
        cards = self.create_pearl_cards(users, options['cards_per_user'])

        self.stdout.write("🚊 Creating journey history...")
        self.create_journey_history(
            cards,
            stations,
            options['journey_days'],
            options['max_journeys_per_day']
        )

        self.display_summary(users, zones, stations, cards)

    def clear_all_data(self):
        """Clear all existing data."""
        Journey.objects.all().delete()
        Station.objects.all().delete()
        FareRule.objects.all().delete()
        Zone.objects.all().delete()
        # Only delete non-superuser users to preserve admin access
        User.objects.filter(is_superuser=False).delete()
        self.stdout.write("  ✅ Cleared all existing data")

    def create_users(self, count):
        """Create test users including admin and regular users."""
        users = []

        # Create admin user if it doesn't exist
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
        else:
            self.stdout.write(f"  ℹ️  Admin user already exists: {admin_user.username}")

        # Create test staff user
        staff_user, created = User.objects.get_or_create(
            username='staff',
            defaults={
                'email': 'staff@pearlcard.com',
                'first_name': 'Staff',
                'last_name': 'Member',
                'is_staff': True,
                'is_superuser': False,
            }
        )
        if created:
            staff_user.set_password('staff123')
            staff_user.save()
            self.stdout.write(f"  ✅ Created staff user: {staff_user.username}")

        users.extend([admin_user, staff_user])

        # Create regular test users
        for i in range(count):
            username = f"user{i+1:02d}"
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f"{username}@example.com",
                    'first_name': fake.first_name(),
                    'last_name': fake.last_name(),
                    'is_staff': False,
                    'is_superuser': False,
                }
            )
            if created:
                user.set_password('password123')
                user.save()
                self.stdout.write(f"  ✅ Created user: {user.username} ({user.full_name})")

            users.append(user)

        return users

    def create_zones(self):
        """Create the three zones as per the problem statement."""
        zones_data = [
            {
                "number": 1,
                "name": "Zone 1",
                "description": "Central business district and downtown core"
            },
            {
                "number": 2,
                "name": "Zone 2",
                "description": "Inner suburbs and residential areas surrounding the city center"
            },
            {
                "number": 3,
                "name": "Zone 3",
                "description": "Outer suburbs, industrial areas, and airport connections"
            },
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
            status = "✅ Created" if created else "ℹ️  Already exists"
            self.stdout.write(f"  {status}: {fare_rule}")

    def create_stations(self, zones, stations_per_zone):
        """Create realistic stations for each zone."""
        station_names = {
            1: [  # Zone 1 - Central business district
                "Central Station", "City Hall", "Main Square", "Downtown Terminal",
                "Business District", "Government Center", "Financial Plaza",
                "Shopping Mall", "Convention Center", "University Campus",
                "Museum Quarter", "Theater District"
            ],
            2: [  # Zone 2 - Inner suburbs
                "Residential Park", "Community Center", "General Hospital",
                "Sports Complex", "Public Library", "Art Gallery", "Market Square",
                "Industrial Park", "Riverside", "Hillside", "Parkview",
                "Meadowbrook", "Oakwood", "Maplewood"
            ],
            3: [  # Zone 3 - Outer suburbs
                "International Airport", "Suburban Mall", "Tech Park",
                "Residential Heights", "Green Valley", "Lakeside Terminal",
                "Mountain View", "Forest Park", "Outer Ring", "Gateway Plaza",
                "Northpoint", "Southgate", "Eastbridge", "Westfield"
            ]
        }

        stations = []
        for zone_num, zone in zones.items():
            zone_station_names = station_names.get(zone_num, [])

            for i in range(min(stations_per_zone, len(zone_station_names))):
                station_name = zone_station_names[i]
                station_code = f"Z{zone_num}S{i+1:02d}"

                # Generate realistic coordinates (mock data)
                base_lat = 40.7128 + (zone_num - 2) * 0.1  # Roughly NYC area
                base_lng = -74.0060 + (zone_num - 2) * 0.1
                lat_offset = random.uniform(-0.05, 0.05)
                lng_offset = random.uniform(-0.05, 0.05)

                station, created = Station.objects.get_or_create(
                    code=station_code,
                    defaults={
                        "name": station_name,
                        "zone": zone,
                        "address": f"{station_name} Station, {fake.street_address()}, Zone {zone_num}",
                        "latitude": Decimal(str(base_lat + lat_offset)),
                        "longitude": Decimal(str(base_lng + lng_offset)),
                        "is_active": True,
                    }
                )
                stations.append(station)
                status = "✅ Created" if created else "ℹ️  Already exists"
                self.stdout.write(f"  {status}: {station}")

        return stations

    def create_pearl_cards(self, users, cards_per_user):
        """Create PearlCard numbers for users (stored as card_numbers for journeys)."""
        cards = []

        for user in users:
            if user.is_superuser:
                continue  # Skip creating cards for superusers

            for i in range(cards_per_user):
                card_number = self.fare_utils.generate_card_number()
                cards.append({
                    'card_number': card_number,
                    'user': user,
                    'card_type': 'primary' if i == 0 else 'secondary'
                })
                self.stdout.write(f"  ✅ Generated card {card_number} for {user.username}")

        return cards

    def create_journey_history(self, cards, stations, days, max_journeys_per_day):
        """Create realistic journey history for all cards."""
        fare_service = FareService()
        total_journeys = 0
        start_date = date.today() - timedelta(days=days - 1)

        for card_info in cards:
            card_number = card_info['card_number']
            user = card_info['user']

            # Create journey patterns (some users are more active than others)
            activity_level = random.choice(['low', 'medium', 'high'])
            if activity_level == 'low':
                journey_probability = 0.3
                max_daily = min(2, max_journeys_per_day)
            elif activity_level == 'medium':
                journey_probability = 0.6
                max_daily = min(4, max_journeys_per_day)
            else:  # high
                journey_probability = 0.8
                max_daily = max_journeys_per_day

            for day_offset in range(days):
                journey_date = start_date + timedelta(days=day_offset)

                # Skip some days randomly based on activity level
                if random.random() > journey_probability:
                    continue

                # Weekend vs weekday patterns
                is_weekend = journey_date.weekday() >= 5
                if is_weekend:
                    journeys_today = random.randint(0, max(1, max_daily // 2))
                else:
                    journeys_today = random.randint(1, max_daily)

                # Create journeys for this day
                daily_journeys = []
                for _ in range(journeys_today):
                    journey = self.create_realistic_journey(
                        card_number, journey_date, stations, fare_service, daily_journeys
                    )
                    if journey:
                        daily_journeys.append(journey)
                        total_journeys += 1

        self.stdout.write(f"  ✅ Created {total_journeys} journey records")

    def create_realistic_journey(self, card_number, journey_date, stations, fare_service, existing_journeys):
        """Create a realistic journey with logical patterns."""
        # Choose stations with some logic (people often travel between specific zones)
        from_station = random.choice(stations)

        # Create realistic travel patterns
        if existing_journeys:
            # Return journey logic - sometimes people return to where they came from
            last_journey = existing_journeys[-1]
            if random.random() < 0.4:  # 40% chance of return journey
                to_station = last_journey.from_station
            else:
                to_station = self.choose_destination_station(from_station, stations)
        else:
            to_station = self.choose_destination_station(from_station, stations)

        # Generate realistic journey time
        if journey_date == date.today():
            # For today, use past times only
            current_hour = datetime.now().hour
            if current_hour < 6:
                # If it's very early morning, skip creating journeys for today
                return None
            max_hour = min(current_hour, 22)
            journey_hour = random.randint(6, max_hour)
        else:
            # For past dates, use full day
            journey_hour = random.randint(6, 22)  # 6 AM to 10 PM

        journey_minute = random.randint(0, 59)
        journey_time = time(journey_hour, journey_minute)

        try:
            # Calculate fare and create journey
            from_zone = from_station.zone.number
            to_zone = to_station.zone.number
            fare_amount = fare_service.get_fare_for_zones(from_zone, to_zone)

            # Create tap times (tap in and tap out)
            journey_datetime = datetime.combine(journey_date, journey_time)
            tap_in_time = timezone.make_aware(journey_datetime)

            # Journey duration between 5-45 minutes depending on zones
            zone_diff = abs(from_zone - to_zone)
            min_duration = 5 + (zone_diff * 8)  # Base time + zone difference
            max_duration = min_duration + 20
            duration_minutes = random.randint(min_duration, max_duration)
            tap_out_time = tap_in_time + timedelta(minutes=duration_minutes)

            journey = Journey.objects.create(
                from_station=from_station,
                to_station=to_station,
                journey_date=journey_date,
                journey_time=journey_time,
                fare_amount=fare_amount,
                card_number=card_number,
                tap_in_time=tap_in_time,
                tap_out_time=tap_out_time,
            )

            return journey

        except Exception as e:
            self.stdout.write(f"  ⚠️  Error creating journey: {e}")
            return None

    def choose_destination_station(self, from_station, stations):
        """Choose a destination station with realistic travel patterns."""
        from_zone = from_station.zone.number

        # Travel patterns:
        # - 60% same zone travel
        # - 30% adjacent zone travel
        # - 10% distant zone travel
        rand = random.random()

        if rand < 0.6:  # Same zone
            same_zone_stations = [s for s in stations if s.zone.number == from_zone and s != from_station]
            if same_zone_stations:
                return random.choice(same_zone_stations)
        elif rand < 0.9:  # Adjacent zone
            adjacent_zones = []
            if from_zone > 1:
                adjacent_zones.append(from_zone - 1)
            if from_zone < 3:
                adjacent_zones.append(from_zone + 1)

            if adjacent_zones:
                target_zone = random.choice(adjacent_zones)
                zone_stations = [s for s in stations if s.zone.number == target_zone]
                if zone_stations:
                    return random.choice(zone_stations)

        # Fallback: any different station
        different_stations = [s for s in stations if s != from_station]
        return random.choice(different_stations)

    def display_summary(self, users, zones, stations, cards):
        """Display a summary of created data."""
        journey_count = Journey.objects.count()
        fare_rules_count = FareRule.objects.count()

        self.stdout.write("\n" + "="*60)
        self.stdout.write("🎉 PEARLCARD SYSTEM SEED COMPLETE!")
        self.stdout.write("="*60)
        self.stdout.write(f"👥 Users created: {len(users)}")
        self.stdout.write(f"🏢 Active zones: {len(zones)}")
        self.stdout.write(f"🚇 Active stations: {len(stations)}")
        self.stdout.write(f"💳 PearlCards generated: {len(cards)}")
        self.stdout.write(f"💰 Fare rules: {fare_rules_count}")
        self.stdout.write(f"🚊 Journey records: {journey_count}")
        self.stdout.write("="*60)

        # Display login credentials
        self.stdout.write("\n🔑 LOGIN CREDENTIALS:")
        self.stdout.write("-" * 30)
        self.stdout.write("Admin User:")
        self.stdout.write("  Username: admin")
        self.stdout.write("  Password: admin123")
        self.stdout.write("  URL: /admin/")
        self.stdout.write("")
        self.stdout.write("Staff User:")
        self.stdout.write("  Username: staff")
        self.stdout.write("  Password: staff123")
        self.stdout.write("")
        self.stdout.write("Regular Users:")
        self.stdout.write("  Username: user01, user02, ... user10")
        self.stdout.write("  Password: password123")
        self.stdout.write("-" * 30)

        # Display fare matrix
        self.stdout.write("\n💰 FARE MATRIX:")
        self.stdout.write("-" * 30)
        zones_list = Zone.objects.filter(is_active=True).order_by('number')

        # Header
        header = "From\\To"
        for zone in zones_list:
            header += f"\tZ{zone.number}"
        self.stdout.write(header)

        # Rows
        for from_zone in zones_list:
            row = f"Z{from_zone.number}"
            for to_zone in zones_list:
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

        self.stdout.write("-" * 30)
        self.stdout.write("🚀 Ready for development and testing!")
