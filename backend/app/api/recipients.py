
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models.recipient_partner import RecipientPartner

from app.schemas.recipient import (
    RecipientCreate,
    RecipientResponse
)


router = APIRouter(
    prefix="/recipients",
    tags=["Recipient Partners"]
)


@router.post(
    "/",
    response_model=RecipientResponse
)
def create_recipient(
    data: RecipientCreate,
    db: Session = Depends(get_db)
):
    recipient = RecipientPartner(
        name=data.name,
        contact_person=data.contact_person,
        phone=data.phone,
        address=data.address
    )

    try:
        db.add(recipient)
        db.commit()
        db.refresh(recipient)
        return recipient

    except Exception:
        db.rollback()
        raise


@router.get(
    "/",
    response_model=list[RecipientResponse]
)
def get_recipients(
    db: Session = Depends(get_db)
):
    return (
        db.query(RecipientPartner)
        .order_by(RecipientPartner.name)
        .all()
    )


@router.get(
    "/{recipient_id}",
    response_model=RecipientResponse
)
def get_recipient(
    recipient_id: int,
    db: Session = Depends(get_db)
):
    recipient = db.query(RecipientPartner).filter(
        RecipientPartner.id == recipient_id
    ).first()

    if recipient is None:
        raise HTTPException(
            status_code=404,
            detail="Recipient not found."
        )

    return recipient


@router.patch("/{recipient_id}/approval", response_model=RecipientResponse)
def set_approval(recipient_id: int, active: bool, db: Session = Depends(get_db)):
    recipient = db.get(RecipientPartner, recipient_id)
    if recipient is None:
        raise HTTPException(404, "Recipient not found.")
    recipient.is_active = active
    db.commit()
    db.refresh(recipient)
    return recipient
