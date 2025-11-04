"""Management command to generate test journey data for PearlCard system."""

import random
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from pearlcard.models import Journey, Station
from pearlcard.services.fare_service import FareService
from pearlcard.utils.fare_utils import generate_card_number


class Command(BaseCommand):
    """Generate test journey data for PearlCard system."""

    help = "Generate test journey data for testing and demonstration purposes"

    def add_arguments(self, parser):
        """Add command arguments."""
        parser.add_argument(
            '--cards',
            type=int,
            default=10,
            help='Number of unique cards to generate journeys for (default: 10)',
        )
        parser.add_argument(
            '--days',
            type=int,
            default=7,
            help='Number of days to generate journeys for (default: 7)',
        )
        parser.add_argument(
            '--max-journeys-per-day',
            type=int,
            default=8,
            help='Maximum journeys per card per day (default: 8)',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing journey data before generating new data',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        """Handle the command execution."""
        if options['clear']:
            self.stdout.write("Clearing existing journey data...")
            Journey.objects.all().delete()
            self.stdout.write("Cleared existing journey data.")

        # Check if we have stations
        stations = list(Station.objects.filter(is_active=True))
        if not stations:
            self.stdout.write(
                self.style.ERROR(
                    "No active stations found. Please run 'setup_pearlcard_data' first."
                )
            )
            return

        self.stdout.write(f"Found {len(stations)} active stations.")

        # Generate card numbers
        card_numbers = [generate_card_number() for _ in range(options['cards'])]
        self.stdout.write(f"Generated {len(card_numbers)} card numbers.")

        # Initialize fare service
        fare_service = FareService()

        # Generate journeys
        total_journeys = 0
        start_date = date.today() - timedelta(days=options['days'] - 1)

        for day_offset in range(options['days']):
            journey_date = start_date + timedelta(days=day_offset)

            for card_number in card_numbers:
                journeys_today = random.randint(0, options['max_journeys_per_day'])

                for _ in range(journeys_today):
                    journey = self.create_random_journey(
                        card_number, journey_date, stations, fare_service
                    )
                    if journey:
                        total_journeys += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully generated {total_journeys} test journeys!"
            )
        )

        self.display_summary(card_numbers, options['days'])

    def create_random_journey(self, card_number, journey_date, stations, fare_service):
        """Create a random journey for a card on a specific date."""
        try:
            # Select random stations
            from_station = random.choice(stations)
            to_station = random.choice(stations)

            # Ensure different stations (though same zone is allowed)
            while from_station == to_station:
                to_station = random.choice(stations)

            # Generate random time (6 AM to 11 PM)
            hour = random.randint(6, 23)
            minute = random.randint(0, 59)
            journey_time = time(hour, minute)

            # Create journey with calculated fare
            journey = fare_service.create_journey_record(
                from_station_id=from_station.id,
                to_station_id=to_station.id,
                card_number=card_number,
                journey_date=journey_date,
                journey_time=journey_time,
            )

            # Add optional tap times (simulate realistic metro usage)
            if random.random() > 0.3:  # 70% chance of having tap times
                tap_in_datetime = datetime.combine(journey_date, journey_time)
                # Journey duration between 5-45 minutes
                duration_minutes = random.randint(5, 45)
                tap_out_datetime = tap_in_datetime + timedelta(minutes=duration_minutes)

                journey.tap_in_time = tap_in_datetime
                journey.tap_out_time = tap_out_datetime
                journey.save()

            return journey

        except Exception as e:
            self.stdout.write(
                self.style.WARNING(f"Failed to create journey: {e}")
            )
            return None

    def display_summary(self, card_numbers, days):
        """Display a summary of generated journey data."""
        from django.db.models import Sum

        total_journeys = Journey.objects.count()
        total_fare = Journey.objects.aggregate(
            total=Sum('fare_amount')
        )['total'] or Decimal('0.00')

        self.stdout.write("\n" + "="*50)
        self.stdout.write("JOURNEY DATA SUMMARY")
        self.stdout.write("="*50)
        self.stdout.write(f"Total Journeys: {total_journeys}")
        self.stdout.write(f"Total Fare Amount: ${total_fare}")
        self.stdout.write(f"Average Fare per Journey: ${total_fare / total_journeys if total_journeys > 0 else 0:.2f}")
        self.stdout.write(f"Cards with Journeys: {len(card_numbers)}")
        self.stdout.write(f"Days of Data: {days}")
        self.stdout.write("="*50)

        # Show sample journeys
        sample_journeys = Journey.objects.select_related(
            'from_station__zone', 'to_station__zone'
        ).order_by('-created_at')[:5]

        if sample_journeys:
            self.stdout.write("\nSAMPLE JOURNEYS:")
            self.stdout.write("-"*80)
            for journey in sample_journeys:
                self.stdout.write(
                    f"{journey.card_number} | {journey.journey_date} {journey.journey_time} | "
                    f"{journey.from_station.name} (Z{journey.from_station.zone.number}) → "
                    f"{journey.to_station.name} (Z{journey.to_station.zone.number}) | "
                    f"${journey.fare_amount}"
                )
            self.stdout.write("-"*80)

        # Show daily statistics
        from django.db.models import Count, Sum
        daily_stats = Journey.objects.values('journey_date').annotate(
            journey_count=Count('id'),
            daily_fare=Sum('fare_amount')
        ).order_by('-journey_date')[:7]

        if daily_stats:
            self.stdout.write("\nDAILY STATISTICS (Last 7 days):")
            self.stdout.write("-"*40)
            for stat in daily_stats:
                self.stdout.write(
                    f"{stat['journey_date']} | "
                    f"Journeys: {stat['journey_count']} | "
                    f"Total Fare: ${stat['daily_fare']}"
                )
            self.stdout.write("-"*40)

        # Show zone usage statistics
        from collections import Counter
        zone_usage = Counter()
        for journey in Journey.objects.select_related('from_station__zone', 'to_station__zone'):
            zone_usage[f"Zone {journey.from_station.zone.number}"] += 1
            zone_usage[f"Zone {journey.to_station.zone.number}"] += 1

        if zone_usage:
            self.stdout.write("\nZONE USAGE STATISTICS:")
            self.stdout.write("-"*30)
            for zone, count in zone_usage.most_common():
                self.stdout.write(f"{zone}: {count} station visits")
            self.stdout.write("-"*30)
