
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    Numeric,
    Boolean,
    CheckConstraint,
    UniqueConstraint,
    func
)

from app.db.database import Base


class SurplusListing(Base):
    __tablename__ = "surplus_listings"

    __table_args__ = (
        CheckConstraint(
            "quantity_available > 0",
            name="check_quantity_available"
        ),
        CheckConstraint(
            "quantity_remaining >= 0",
            name="check_quantity_remaining"
        ),
        CheckConstraint(
            "quantity_remaining <= quantity_available",
            name="check_quantity_remaining_limit"
        ),
        UniqueConstraint(
            "meal_item_id",
            name="unique_surplus_per_meal_item"
        )
    )

    id = Column(Integer, primary_key=True, index=True)

    meal_item_id = Column(
        Integer,
        ForeignKey("meal_items.id"),
        nullable=False
    )

    quantity_available = Column(
        Numeric(10, 2),
        nullable=False
    )

    quantity_remaining = Column(
        Numeric(10, 2),
        nullable=False
    )

    status = Column(
        String(30),
        nullable=False,
        default="pending_verification"
    )

    safety_verified = Column(
        Boolean,
        nullable=False,
        default=False
    )

    verified_by = Column(String(120), nullable=True)

    safety_notes = Column(String(500), nullable=True)

    verified_at = Column(DateTime, nullable=True)

    prepared_at = Column(DateTime, nullable=True)

    expires_at = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )
