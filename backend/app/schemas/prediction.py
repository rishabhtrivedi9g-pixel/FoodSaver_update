from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class PredictionCreate(BaseModel):
    meal_item_id: int = Field(gt=0)

    predicted_leftover: Decimal = Field(
        ge=0,
        max_digits=10,
        decimal_places=2
    )

    model_version: str = Field(
        min_length=1,
        max_length=50
    )


class PredictionResponse(BaseModel):
    id: int
    meal_item_id: int
    predicted_leftover: Decimal
    model_version: str
    created_at: datetime
    food_name: str | None = None
    warning: str | None = None

    model_config = ConfigDict(from_attributes=True)
