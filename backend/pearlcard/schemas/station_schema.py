from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class StationBase(BaseModel):
    """Base schema for Station."""
    name: str = Field(..., description="Station name", max_length=200)
    code: str = Field(..., description="Station code", max_length=10)
    zone_id: int = Field(..., description="Zone ID this station belongs to")
    address: str | None = Field(None, description="Station address")
    latitude: Decimal | None = Field(None, description="Station latitude")
    longitude: Decimal | None = Field(None, description="Station longitude")
    is_active: bool = Field(True, description="Whether station is active")


class StationCreate(StationBase):
    """Schema for creating a new station."""


class StationUpdate(BaseModel):
    """Schema for updating a station."""
    name: str | None = Field(None, max_length=200)
    code: str | None = Field(None, max_length=10)
    zone_id: int | None = None
    address: str | None = None
    latitude: Decimal | None = None
    longitude: Decimal | None = None
    is_active: bool | None = None


class StationResponse(StationBase):
    """Schema for station response."""
    id: int
    zone_number: int = Field(..., description="Zone number")
    zone_name: str = Field(..., description="Zone name")
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
