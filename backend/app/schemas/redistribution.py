
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class RedistributionResponse(BaseModel):
    id: int
    surplus_listing_id: int
    recipient_id: int
    quantity_distributed: Decimal
    status: str
    notes: str | None
    distributed_at: datetime

    model_config = ConfigDict(from_attributes=True)
