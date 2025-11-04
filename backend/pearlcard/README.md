# PearlCard Metro Fare System

The PearlCard module implements a comprehensive fare calculation system for the Pearly city metro system. This module handles zone-based fare calculations, journey tracking, and provides APIs for fare computation.

## Overview

The PearlCard system is designed around a zone-based fare structure where:

- Zone 1 is the central zone
- Zone 2 surrounds Zone 1
- Zone 3 surrounds Zone 2
- Each station belongs to a specific zone
- Fare is calculated based on origin and destination zones

## Fare Structure

Based on the problem specification:

| From Zone | To Zone | Fare Amount |
| --------- | ------- | ----------- |
| 1         | 1       | $40.00      |
| 1         | 2       | $55.00      |
| 2         | 1       | $55.00      |
| 1         | 3       | $65.00      |
| 3         | 1       | $65.00      |
| 2         | 2       | $35.00      |
| 2         | 3       | $45.00      |
| 3         | 2       | $45.00      |
| 3         | 3       | $30.00      |

## Architecture

The module follows a modular architecture with clear separation of concerns:

```
pearlcard/
├── models/           # Data models
├── schemas/          # Pydantic schemas for API validation
├── controllers/      # API controllers
├── services/         # Business logic services
├── utils/           # Utility functions
├── admin/           # Django admin configuration
├── management/      # Management commands
└── tests/           # Comprehensive test suite
```

## Models

### Zone

Represents a fare zone in the metro system.

- `number`: Zone number (1, 2, 3, etc.)
- `name`: Zone display name
- `description`: Optional zone description
- `is_active`: Whether the zone is currently active

### Station

Represents a metro station.

- `name`: Station name
- `code`: Unique station code
- `zone`: Foreign key to Zone
- `address`: Station address
- `latitude/longitude`: GPS coordinates (optional)
- `is_active`: Whether the station is currently active

### FareRule

Defines fare amounts between zones.

- `from_zone`: Origin zone
- `to_zone`: Destination zone
- `fare_amount`: Fare amount for this zone combination
- `is_active`: Whether this fare rule is active

### Journey

Records individual journeys made with PearlCards.

- `from_station`: Origin station
- `to_station`: Destination station
- `journey_date`: Date of journey
- `journey_time`: Time of journey
- `fare_amount`: Calculated fare amount
- `card_number`: PearlCard number used
- `tap_in_time/tap_out_time`: Optional tap timestamps

## Services

### FareService

Core business logic for fare calculations.

Key methods:

- `get_fare_for_zones(from_zone, to_zone)`: Get fare for zone combination
- `calculate_journey_fare(journey_input)`: Calculate fare for single journey
- `calculate_daily_fare(journeys)`: Calculate total fare for daily journeys
- `create_journey_record()`: Create journey with calculated fare
- `get_daily_journeys_summary()`: Get summary for card/date

Features:

- Intelligent caching for performance
- Comprehensive validation
- Transaction safety
- Error handling with custom exceptions

## API Endpoints

### Fare Controller (`/api/pearlcard/fare/`)

#### POST `/calculate`

Main endpoint for fare calculation. Accepts up to 20 journeys per day.

**Request:**

```json
{
  "journeys": [
    { "from_zone": 1, "to_zone": 2 },
    { "from_zone": 2, "to_zone": 3 }
  ]
}
```

**Response:**

```json
{
  "journeys": [
    {
      "from_zone": 1,
      "to_zone": 2,
      "fare_amount": "55.00",
      "is_same_zone": false,
      "journey_number": 1
    }
  ],
  "total_fare": "100.00",
  "journey_count": 2
}
```

#### GET `/zones/{from_zone}/to/{to_zone}`

Get fare for specific zone combination.

#### GET `/matrix`

Get complete fare matrix for all zones.

#### GET `/rules`

Get all active fare rules.

#### GET `/zones`

Get all active zones.

#### POST `/validate`

Validate journey data without calculating fares.

### Journey Controller (`/api/pearlcard/journey/`)

#### POST `/`

Create a new journey record.

#### GET `/{journey_id}`

Get specific journey details.

#### GET `/`

List journeys with optional filtering by card number and date range.

#### GET `/daily/{card_number}/{date}`

Get daily journey summary for a specific card and date.

#### GET `/stations`

Get all active stations.

#### GET `/stats/{card_number}`

Get usage statistics for a specific card.

#### DELETE `/{journey_id}`

Delete a journey record.

## Utilities

The `utils/fare_utils.py` module provides helper functions:

- Zone and station validation
- Fare calculation utilities
- Journey data validation
- Card number generation
- Bulk validation functions

## Management Commands

### `setup_pearlcard_data`

Sets up the complete PearlCard system with zones, stations, and fare rules.

```bash
python manage.py setup_pearlcard_data
python manage.py setup_pearlcard_data --clear  # Clear existing data first
python manage.py setup_pearlcard_data --zones-only  # Only create zones and fare rules
```

### `generate_test_journeys`

Generates test journey data for development and testing.

```bash
python manage.py generate_test_journeys
python manage.py generate_test_journeys --cards 20 --days 14  # 20 cards, 14 days
python manage.py generate_test_journeys --clear  # Clear existing journeys first
```

## Testing

Comprehensive test suite covering:

- **Service Tests**: Business logic validation
- **Utility Tests**: Helper function validation
- **Controller Tests**: API endpoint testing
- **Model Tests**: Data model validation

Run tests:

```bash
python manage.py test pearlcard
```

## Usage Examples

### Basic Fare Calculation

```python
from pearlcard.services.fare_service import FareService
from pearlcard.schemas.journey_schema import JourneyInput

fare_service = FareService()

# Single journey
journey = JourneyInput(from_zone=1, to_zone=2)
result = fare_service.calculate_journey_fare(journey)
print(f"Fare: ${result['fare_amount']}")

# Multiple journeys
journeys = [
    JourneyInput(from_zone=1, to_zone=2),
    JourneyInput(from_zone=2, to_zone=3),
]
daily_result = fare_service.calculate_daily_fare(journeys)
print(f"Total daily fare: ${daily_result['total_fare']}")
```

### Creating Journey Records

```python
from pearlcard.services.fare_service import FareService

fare_service = FareService()

journey = fare_service.create_journey_record(
    from_station_id=1,
    to_station_id=2,
    card_number="CARD-1234-5678-9012"
)
print(f"Journey created with fare: ${journey.fare_amount}")
```

### Using Utilities

```python
from pearlcard.utils.fare_utils import (
    validate_zone_number,
    calculate_fare_amount,
    get_fare_breakdown
)

# Validate zone
if validate_zone_number(1):
    print("Zone 1 is valid")

# Calculate fare
fare = calculate_fare_amount(1, 2)
print(f"Zone 1 to Zone 2: ${fare}")

# Get detailed breakdown
breakdown = get_fare_breakdown(1, 2)
print(f"Breakdown: {breakdown}")
```

## Performance Considerations

- **Caching**: FareService implements intelligent caching for zones, stations, and fare rules
- **Database Optimization**: Proper indexing on frequently queried fields
- **Bulk Operations**: Support for bulk validation and processing
- **Pagination**: Built-in pagination for large result sets

## Error Handling

The system provides comprehensive error handling:

- **ValidationError**: For invalid input data
- **FareCalculationError**: For fare calculation issues
- **HTTP Error Responses**: Proper HTTP status codes and error messages

## Security Considerations

- Input validation at multiple layers
- SQL injection protection through ORM
- Rate limiting considerations for API endpoints
- Audit trail through journey records

## Future Enhancements

The system is designed to support future enhancements:

- Peak hour pricing (multiplier system already in place)
- Dynamic fare rules
- Multi-currency support
- Real-time journey tracking
- Integration with payment systems
- Mobile app support

## Configuration

The system uses Django settings for configuration:

- Database connection settings
- Cache configuration
- API rate limiting
- Logging configuration

## Monitoring and Logging

- Comprehensive logging throughout the system
- Performance metrics tracking
- Error monitoring and alerting
- Usage statistics and analytics
