
from pydantic import BaseModel, ConfigDict, Field


class RecipientCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)

    contact_person: str | None = Field(
        default=None,
        max_length=120
    )

    phone: str | None = Field(
        default=None,
        max_length=20
    )

    address: str | None = Field(
        default=None,
        max_length=255
    )


class RecipientResponse(BaseModel):
    id: int
    name: str
    contact_person: str | None
    phone: str | None
    address: str | None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
