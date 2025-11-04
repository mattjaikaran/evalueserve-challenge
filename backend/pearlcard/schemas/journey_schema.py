from __future__ import annotations

from datetime import date, datetime, time
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class JourneyBase(BaseModel):
    """Base schema for Journey."""
    from_station_id: UUID = Field(..., description="Origin station ID")
    to_station_id: UUID = Field(..., description="Destination station ID")
    journey_date: date = Field(..., description="Journey date")
    journey_time: time = Field(..., description="Journey time")
    card_number: str = Field(..., description="PearlCard number", max_length=50)


class JourneyCreate(JourneyBase):
    """Schema for creating a new journey."""


class JourneyInput(BaseModel):
    """Schema for journey input in fare calculation."""
    from_zone: int = Field(..., description="Origin zone number", ge=1)
    to_zone: int = Field(..., description="Destination zone number", ge=1)


class JourneyResponse(JourneyBase):
    """Schema for journey response."""
    id: UUID
    fare_amount: Decimal = Field(..., description="Calculated fare amount")
    from_station_name: str = Field(..., description="Origin station name")
    to_station_name: str = Field(..., description="Destination station name")
    from_zone_number: int = Field(..., description="Origin zone number")
    to_zone_number: int = Field(..., description="Destination zone number")
    is_same_zone: bool = Field(..., description="Whether journey is within same zone")
    tap_in_time: Optional[datetime] = Field(None, description="Tap in time")
    tap_out_time: Optional[datetime] = Field(None, description="Tap out time")
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        json_encoders = {
            UUID: str
        }


class FareCalculationRequest(BaseModel):
    """Schema for fare calculation request."""
    journeys: List[JourneyInput] = Field(
        ...,
        description="List of journeys for fare calculation",
        max_items=20
    )


class FareCalculationResponse(BaseModel):
    """Schema for fare calculation response."""
    journeys: List[dict] = Field(..., description="Journey details with calculated fares")
    total_fare: Decimal = Field(..., description="Total daily fare amount")
    journey_count: int = Field(..., description="Number of journeys")


class DailyJourneysSummary(BaseModel):
    """Schema for daily journeys summary."""
    summary_date: date = Field(..., description="Journey date", alias="date")
    card_number: str = Field(..., description="PearlCard number")
    journeys: List[JourneyResponse] = Field(..., description="List of journeys")
    total_fare: Decimal = Field(..., description="Total fare for the day")
    journey_count: int = Field(..., description="Number of journeys")
