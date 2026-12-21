from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import create_token, current_user, hasher
from app.db.database import get_db
from app.db.models.recipient_partner import RecipientPartner
from app.db.models.user import User
from app.schemas.auth import Login, NgoRegister

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register-ngo", status_code=201)
def register_ngo(data: NgoRegister, db: Session = Depends(get_db)):
    partner = RecipientPartner(name=data.name, contact_person=data.contact_person,
                               phone=data.phone, address=data.address, is_active=False)
    try:
        db.add(partner)
        db.flush()
        db.add(User(email=data.email.strip().lower(), password_hash=hasher.hash(data.password),
                    role="ngo", recipient_id=partner.id))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This email is already registered.")
    return {"message": "Registered. Wait for mess staff to approve your account."}


@router.post("/login")
def login(data: Login, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email.strip().lower()).first()
    if not user or not user.is_active or not hasher.verify(data.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password.")
    return {"access_token": create_token(user), "token_type": "bearer", "role": user.role}


@router.get("/me")
def me(user: User = Depends(current_user)):
    return {"id": user.id, "email": user.email, "role": user.role}
