
from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    String,
    DateTime,
    Numeric,
    CheckConstraint,
    UniqueConstraint,
    func
)

from app.db.database import Base


class PredictionRecord(Base):
    __tablename__ = "prediction_records"

    __table_args__ = (
        CheckConstraint(
            "predicted_leftover >= 0",
            name="check_predicted_leftover"
        ),
        UniqueConstraint("meal_item_id", "model_version", name="unique_prediction_per_model"),
    )

    id = Column(Integer, primary_key=True, index=True)

    meal_item_id = Column(
        Integer,
        ForeignKey("meal_items.id"),
        nullable=False
    )

    predicted_leftover = Column(
        Numeric(10, 2),
        nullable=False
    )

    model_version = Column(String(50), nullable=False)

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )
