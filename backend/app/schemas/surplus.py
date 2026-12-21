
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class SurplusCreate(BaseModel):
    meal_item_id: int = Field(gt=0)

    quantity_available: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2
    )


    prepared_at: datetime
    expires_at: datetime


class SafetyVerification(BaseModel):
    approved: bool

    safety_notes: str | None = Field(
        default=None,
        max_length=500
    )


class SurplusResponse(BaseModel):
    id: int
    meal_item_id: int
    quantity_available: Decimal
    quantity_remaining: Decimal
    status: str
    safety_verified: bool
    verified_by: str | None
    safety_notes: str | None
    verified_at: datetime | None
    created_at: datetime
    prepared_at: datetime | None
    expires_at: datetime | None
    food_name: str | None = None

    model_config = ConfigDict(from_attributes=True)
