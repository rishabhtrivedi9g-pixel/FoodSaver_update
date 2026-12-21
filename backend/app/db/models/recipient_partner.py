
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    func
)

from app.db.database import Base


class RecipientPartner(Base):
    __tablename__ = "recipient_partners"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    contact_person = Column(String(120), nullable=True)

    phone = Column(String(20), nullable=True)

    address = Column(String(255), nullable=True)

    is_active = Column(Boolean, nullable=False, default=True)

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )
