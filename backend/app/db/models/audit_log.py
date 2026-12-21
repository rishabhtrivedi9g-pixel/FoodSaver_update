from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from app.db.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(Integer, nullable=False)
    action = Column(String(50), nullable=False)
    details = Column(String(500), nullable=True)
    created_at = Column(DateTime, nullable=False)
