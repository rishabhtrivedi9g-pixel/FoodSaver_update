import os
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models.audit_log import AuditLog
from app.db.models.user import User

IST = ZoneInfo("Asia/Kolkata")
SECRET = os.getenv("JWT_SECRET", "")
if len(SECRET) < 32:
    raise ValueError("JWT_SECRET must be set and at least 32 characters long.")
hasher = PasswordHash.recommended()
bearer = HTTPBearer()


def now_ist() -> datetime:
    """All business times are stored as naive Asia/Kolkata time."""
    return datetime.now(IST).replace(tzinfo=None)


def to_ist(value: datetime) -> datetime:
    return value.astimezone(IST).replace(tzinfo=None) if value.tzinfo else value


def create_token(user: User) -> str:
    expires = datetime.now(timezone.utc) + timedelta(hours=8)
    return jwt.encode({"sub": str(user.id), "exp": expires}, SECRET, algorithm="HS256")


def current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer),
                 db: Session = Depends(get_db)) -> User:
    try:
        payload = jwt.decode(credentials.credentials, SECRET, algorithms=["HS256"])
        user = db.get(User, int(payload["sub"]))
    except (jwt.InvalidTokenError, KeyError, ValueError):
        user = None
    if user is None or not user.is_active:
        raise HTTPException(401, "Invalid or expired login.")
    return user


def require_staff(user: User = Depends(current_user)) -> User:
    if user.role != "mess_staff":
        raise HTTPException(403, "Mess staff access required.")
    return user


def require_ngo(user: User = Depends(current_user), db: Session = Depends(get_db)) -> User:
    from app.db.models.recipient_partner import RecipientPartner
    partner = db.get(RecipientPartner, user.recipient_id) if user.role == "ngo" else None
    if partner is None or not partner.is_active:
        raise HTTPException(403, "An approved NGO account is required.")
    return user


def audit(db: Session, user: User, entity: str, entity_id: int, action: str, details: str | None = None):
    db.add(AuditLog(user_id=user.id, entity_type=entity, entity_id=entity_id,
                    action=action, details=details, created_at=now_ist()))
