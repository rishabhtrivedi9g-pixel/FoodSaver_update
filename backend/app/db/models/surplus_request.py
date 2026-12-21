from sqlalchemy import CheckConstraint, Column, DateTime, ForeignKey, Integer, Numeric, String
from app.db.database import Base


class SurplusRequest(Base):
    __tablename__ = "surplus_requests"
    __table_args__ = (CheckConstraint("quantity > 0", name="check_request_quantity"),)
    id = Column(Integer, primary_key=True)
    listing_id = Column(Integer, ForeignKey("surplus_listings.id"), nullable=False, index=True)
    recipient_id = Column(Integer, ForeignKey("recipient_partners.id"), nullable=False, index=True)
    quantity = Column(Numeric(10, 2), nullable=False)
    status = Column(String(20), nullable=False, default="pending")
    note = Column(String(500), nullable=True)
    decided_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    decided_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False)
