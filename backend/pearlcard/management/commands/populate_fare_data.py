from django.core.management.base import BaseCommand
from pearlcard.models import Zone, FareRule


class Command(BaseCommand):
    """Management command to populate initial zones and fare rules."""
    
    help = "Populate initial zones and fare rules for the PearlCard system"

    def handle(self, *args, **options):
        """Create zones and fare rules based on the requirements."""
        self.stdout.write("Creating zones...")
        
        # Create zones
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
                }
            )
            zones[zone.number] = zone
            status = "Created" if created else "Already exists"
            self.stdout.write(f"  {status}: {zone}")
        
        self.stdout.write("Creating fare rules...")
        
        # Fare rules based on requirements:
        # 1 - 1: 40
        # 1 - 2 or 2 - 1: 55
        # 1 - 3 or 3 - 1: 65
        # 2 - 2: 35
        # 2 - 3 or 3 - 2: 45
        # 3 - 3: 30
        fare_rules_data = [
            {"from_zone": 1, "to_zone": 1, "fare_amount": 40},
            {"from_zone": 1, "to_zone": 2, "fare_amount": 55},
            {"from_zone": 2, "to_zone": 1, "fare_amount": 55},
            {"from_zone": 1, "to_zone": 3, "fare_amount": 65},
            {"from_zone": 3, "to_zone": 1, "fare_amount": 65},
            {"from_zone": 2, "to_zone": 2, "fare_amount": 35},
            {"from_zone": 2, "to_zone": 3, "fare_amount": 45},
            {"from_zone": 3, "to_zone": 2, "fare_amount": 45},
            {"from_zone": 3, "to_zone": 3, "fare_amount": 30},
        ]
        
        for rule_data in fare_rules_data:
            fare_rule, created = FareRule.objects.get_or_create(
                from_zone=zones[rule_data["from_zone"]],
                to_zone=zones[rule_data["to_zone"]],
                defaults={"fare_amount": rule_data["fare_amount"]}
            )
            status = "Created" if created else "Already exists"
            self.stdout.write(f"  {status}: {fare_rule}")
        
        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully populated {Zone.objects.count()} zones "
                f"and {FareRule.objects.count()} fare rules"
            )
        )
