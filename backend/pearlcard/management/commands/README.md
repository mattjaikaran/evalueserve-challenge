# PearlCard Management Commands

This directory contains Django management commands for setting up and managing PearlCard system data.

## Available Commands

### 1. `seed_essential_data` - Quick Setup

**Recommended for development**

Creates minimal essential data for quick development setup:

- Admin user (admin/admin123)
- Test user (testuser/test123)
- 3 zones with fare rules
- 9 essential stations (3 per zone)

```bash
python manage.py seed_essential_data
python manage.py seed_essential_data --clear  # Clear existing data first
```

### 2. `seed_all_data` - Complete Test Data

**Recommended for comprehensive testing**

Creates complete test dataset with realistic data:

- Multiple users with different activity patterns
- All zones, stations, and fare rules
- PearlCard numbers for each user
- 30 days of realistic journey history
- Comprehensive test data for all models

```bash
python manage.py seed_all_data
python manage.py seed_all_data --clear --users 20 --journey-days 60
```

**Options:**

- `--clear`: Clear all existing data before seeding
- `--users N`: Number of regular users to create (default: 10)
- `--stations-per-zone N`: Stations per zone (default: 8)
- `--cards-per-user N`: Cards per user (default: 2)
- `--journey-days N`: Days of journey history (default: 30)
- `--max-journeys-per-day N`: Max journeys per card per day (default: 6)

### 3. `setup_pearlcard_data` - Infrastructure Only

Creates zones, stations, and fare rules without users or journeys:

```bash
python manage.py setup_pearlcard_data
python manage.py setup_pearlcard_data --clear --stations-per-zone 10
```

### 4. `generate_test_journeys` - Journey Data Only

Generates journey data for existing cards and stations:

```bash
python manage.py generate_test_journeys --cards 5 --days 14
```

### 5. `populate_fare_data` - Fare Rules Only

Creates only zones and fare rules:

```bash
python manage.py populate_fare_data
```

## Recommended Workflow

### For Development

```bash
# Quick setup with essential data
python manage.py seed_essential_data --clear
```

### For Testing/Demo

```bash
# Complete setup with realistic test data
python manage.py seed_all_data --clear --users 15 --journey-days 45
```

### For Production Setup

```bash
# Setup infrastructure only, then add real data
python manage.py setup_pearlcard_data --clear
# Add real users, stations, and journeys through admin or API
```

## Login Credentials

After running seed commands, you can login with:

**Admin Access:**

- Username: `admin`
- Password: `admin123`
- URL: `/admin/`

**Test User:**

- Username: `testuser` (essential) or `user01`, `user02`, etc. (full seed)
- Password: `test123` (essential) or `password123` (full seed)

**Staff User (full seed only):**

- Username: `staff`
- Password: `staff123`

## Data Overview

The seeded data includes:

### Zones

- **Zone 1**: Central business district ($40 same-zone)
- **Zone 2**: Inner suburbs ($35 same-zone)
- **Zone 3**: Outer suburbs ($30 same-zone)

### Fare Rules (as per specification)

- Zone 1↔1: $40.00
- Zone 1↔2: $55.00
- Zone 1↔3: $65.00
- Zone 2↔2: $35.00
- Zone 2↔3: $45.00
- Zone 3↔3: $30.00

### Test Data Features

- Realistic station names and locations
- Multiple PearlCards per user
- Journey patterns based on user activity levels
- Weekend vs weekday travel patterns
- Return journey logic
- Realistic travel times and durations

## API Testing

After seeding data, you can test the main API endpoints:

```bash
# Calculate fare for journeys
POST /api/pearlcard/fare/calculate
{
  "journeys": [
    {"from_zone": 1, "to_zone": 2},
    {"from_zone": 2, "to_zone": 3}
  ]
}

# Get zones
GET /api/pearlcard/fare/zones

# Get fare rules
GET /api/pearlcard/fare/rules
```

## Admin Panel

Access the Django admin at `/admin/` to:

- View and manage all seeded data
- Create additional users, stations, journeys
- Monitor system usage and fare calculations
- Export data for analysis
