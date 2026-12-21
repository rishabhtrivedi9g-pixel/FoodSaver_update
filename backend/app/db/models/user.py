from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from app.db.database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # mess_staff | ngo
    recipient_id = Column(Integer, ForeignKey("recipient_partners.id"), nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
