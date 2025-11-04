from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class FareRuleBase(BaseModel):
    """Base schema for FareRule."""
    from_zone_id: UUID = Field(..., description="Origin zone ID")
    to_zone_id: UUID = Field(..., description="Destination zone ID")
    fare_amount: Decimal = Field(..., description="Fare amount", ge=0, decimal_places=2)
    is_active: bool = Field(True, description="Whether fare rule is active")


class FareRuleCreate(FareRuleBase):
    """Schema for creating a new fare rule."""


class FareRuleUpdate(BaseModel):
    """Schema for updating a fare rule."""
    fare_amount: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    is_active: Optional[bool] = None


class FareRuleResponse(FareRuleBase):
    """Schema for fare rule response."""
    id: UUID
    from_zone_number: int = Field(..., description="Origin zone number")
    to_zone_number: int = Field(..., description="Destination zone number")
    is_same_zone: bool = Field(..., description="Whether this is a same-zone rule")
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        json_encoders = {
            UUID: str
        }
