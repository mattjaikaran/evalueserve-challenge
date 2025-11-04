from datetime import datetime

from pydantic import BaseModel, Field


class ZoneBase(BaseModel):
    """Base schema for Zone."""
    number: int = Field(..., description="Zone number", ge=1)
    name: str = Field(..., description="Zone name", max_length=100)
    description: str | None = Field(None, description="Zone description")
    is_active: bool = Field(True, description="Whether zone is active")


class ZoneCreate(ZoneBase):
    """Schema for creating a new zone."""


class ZoneUpdate(BaseModel):
    """Schema for updating a zone."""
    name: str | None = Field(None, max_length=100)
    description: str | None = None
    is_active: bool | None = None


class ZoneResponse(ZoneBase):
    """Schema for zone response."""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
