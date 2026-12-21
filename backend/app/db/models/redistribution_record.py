
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    Numeric,
    CheckConstraint,
    func
)

from app.db.database import Base


class RedistributionRecord(Base):
    __tablename__ = "redistribution_records"

    __table_args__ = (
        CheckConstraint(
            "quantity_distributed > 0",
            name="check_quantity_distributed"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    surplus_listing_id = Column(
        Integer,
        ForeignKey("surplus_listings.id"),
        nullable=False
    )

    recipient_id = Column(
        Integer,
        ForeignKey("recipient_partners.id"),
        nullable=False
    )

    quantity_distributed = Column(
        Numeric(10, 2),
        nullable=False
    )

    status = Column(
        String(30),
        nullable=False,
        default="completed"
    )

    notes = Column(String(500), nullable=True)

    distributed_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )
