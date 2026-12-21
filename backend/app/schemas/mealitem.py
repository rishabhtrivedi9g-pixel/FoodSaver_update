from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field
class MealItemCreate(BaseModel):
    food_id: int = Field(gt=0)
    prepared_quantity: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
class MealItemResponse(BaseModel):
    id: int
    meal_id: int
    food_id: int
    prepared_quantity: Decimal
    actual_leftover: Decimal | None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
class MealItemLeftoverUpdate(BaseModel):
    actual_leftover: Decimal = Field(
        ge=0,
        max_digits=10,
        decimal_places=2
    )