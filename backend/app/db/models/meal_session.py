
from sqlalchemy import (
    Column, Integer, String, Date, DateTime,
    CheckConstraint, UniqueConstraint, func
)

from app.db.database import Base


class MealSession(Base):
    __tablename__ = "meal_sessions"

    __table_args__ = (
        CheckConstraint(
            "meal_type IN ('breakfast', 'lunch', 'dinner')",
            name="check_meal_type"
        ),
        CheckConstraint(
            "expected_attendance >= 0",
            name="check_expected_attendance"
        ),
        UniqueConstraint(
            "meal_date",
            "meal_type",
            name="unique_meal_session"
        )
    )

    id = Column(Integer, primary_key=True, index=True)

    meal_date = Column(Date, nullable=False)

    meal_type = Column(String(20), nullable=False)

    expected_attendance = Column(Integer, nullable=False)

    actual_attendance = Column(Integer, nullable=True, default=None)

    status = Column(
        String(20),
        nullable=False,
        default="scheduled"
    )

    created_at = Column(DateTime, server_default=func.now())
