from decimal import Decimal
from pydantic import BaseModel, Field


class RequestCreate(BaseModel):
    listing_id: int = Field(gt=0)
    quantity: Decimal = Field(gt=0, max_digits=10, decimal_places=2)


class Decision(BaseModel):
    approved: bool
    note: str | None = Field(default=None, max_length=500)
