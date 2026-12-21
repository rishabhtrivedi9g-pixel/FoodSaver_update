from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    DateTime,
    Numeric,
    CheckConstraint,
    UniqueConstraint,
    func
)
from app.db.database import Base
class MealItem(Base):
    __tablename__ = "meal_items"
    __table_args__ = (
        CheckConstraint(
            "prepared_quantity >= 0",
            name="check_prepared_quantity"
        ),
        CheckConstraint(
            "actual_leftover IS NULL OR actual_leftover >= 0",
            name="check_actual_leftover"
        ),
        UniqueConstraint(
            "meal_id",
            "food_id",
            name="unique_food_per_meal"
        )
    )
    id = Column(Integer, primary_key=True, index=True)
    meal_id = Column(
        Integer,
        ForeignKey("meal_sessions.id"),
        nullable=False
    )
    food_id = Column(
        Integer,
        ForeignKey("food_items.id"),
        nullable=False
    )
    prepared_quantity = Column(Numeric(10, 2), nullable=False)
    actual_leftover = Column(Numeric(10, 2), nullable=True)
    created_at = Column(DateTime, server_default=func.now())