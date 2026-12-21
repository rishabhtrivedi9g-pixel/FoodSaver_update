
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import audit, now_ist, require_staff, to_ist
from app.db.database import get_db
from app.db.models import FoodItem, SurplusRequest, User
from app.db.models.meal_item import MealItem
from app.db.models.surplus_listing import SurplusListing

from app.schemas.surplus import (
    SurplusCreate,
    SurplusResponse,
    SafetyVerification
)


router = APIRouter(
    prefix="/surplus",
    tags=["Surplus Management"]
)


@router.post(
    "/",
    response_model=SurplusResponse
)
def create_surplus(
    data: SurplusCreate,
    db: Session = Depends(get_db)
):
    # Find the meal item
    meal_item = db.query(MealItem).filter(
        MealItem.id == data.meal_item_id
    ).first()

    if meal_item is None:
        raise HTTPException(
            status_code=404,
            detail="Meal item not found."
        )

    # Actual leftover must have been recorded
    if meal_item.actual_leftover is None:
        raise HTTPException(
            status_code=400,
            detail="Actual leftover has not been recorded yet."
        )

    # Listing cannot exceed actual leftover
    if data.quantity_available > Decimal(
        str(meal_item.actual_leftover)
    ):
        raise HTTPException(
            status_code=400,
            detail="Listing quantity exceeds actual leftover."
        )

    prepared, expires = to_ist(data.prepared_at), to_ist(data.expires_at)
    if not (prepared <= now_ist() < expires):
        raise HTTPException(422, "Prepared time must be in the past and expiry in the future.")

    # Prevent duplicate listing
    existing = db.query(SurplusListing).filter(
        SurplusListing.meal_item_id == data.meal_item_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="A surplus listing already exists for this meal item."
        )

    listing = SurplusListing(
        meal_item_id=data.meal_item_id,
        quantity_available=data.quantity_available,
        quantity_remaining=data.quantity_available,
        status="pending_verification",
        safety_verified=False,
        prepared_at=prepared,
        expires_at=expires
    )

    try:
        db.add(listing)
        db.commit()
        db.refresh(listing)
        return listing

    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "A surplus listing already exists for this meal item.")

    except Exception:
        db.rollback()
        raise


@router.patch(
    "/{listing_id}/verify",
    response_model=SurplusResponse
)
def verify_surplus(
    listing_id: int,
    data: SafetyVerification,
    db: Session = Depends(get_db),
    user: User = Depends(require_staff)
):
    listing = db.query(SurplusListing).filter(
        SurplusListing.id == listing_id
    ).with_for_update().first()

    if listing is None:
        raise HTTPException(
            status_code=404,
            detail="Surplus listing not found."
        )

    if listing.status != "pending_verification":
        raise HTTPException(
            status_code=400,
            detail="This listing is not awaiting verification."
        )

    if data.approved and (listing.expires_at is None or listing.expires_at <= now_ist()):
        raise HTTPException(409, "Expired food cannot be approved.")

    listing.verified_by = user.email
    listing.safety_notes = data.safety_notes
    listing.verified_at = now_ist()

    if data.approved:
        listing.safety_verified = True
        listing.status = "available"
    else:
        listing.safety_verified = False
        listing.status = "rejected"

    audit(db, user, "listing", listing.id, listing.status, data.safety_notes)

    try:
        db.commit()
        db.refresh(listing)
        return listing

    except Exception:
        db.rollback()
        raise


def present(db: Session, listing: SurplusListing):
    name = (db.query(FoodItem.name).join(MealItem, MealItem.food_id == FoodItem.id)
            .filter(MealItem.id == listing.meal_item_id).scalar())
    result = SurplusResponse.model_validate(listing)
    result.food_name = name
    if listing.status in ("available", "pending_verification") and (
            listing.expires_at is None or listing.expires_at <= now_ist()):
        result.status = "expired"
    return result


@router.get("/", response_model=list[SurplusResponse])
def get_all_surplus(db: Session = Depends(get_db)):
    query = db.query(SurplusListing).order_by(SurplusListing.id.desc()).limit(100)
    return [present(db, listing) for listing in query]


@router.get("/{listing_id}", response_model=SurplusResponse)
def get_surplus(listing_id: int, db: Session = Depends(get_db)):
    listing = db.get(SurplusListing, listing_id)
    if listing is None:
        raise HTTPException(404, "Surplus listing not found.")
    return present(db, listing)


@router.patch("/{listing_id}/cancel", response_model=SurplusResponse)
def cancel_listing(listing_id: int, db: Session = Depends(get_db), user: User = Depends(require_staff)):
    listing = db.query(SurplusListing).filter(SurplusListing.id == listing_id).with_for_update().first()
    if listing is None:
        raise HTTPException(404, "Surplus listing not found.")
    listing.status = "cancelled"
    open_requests = db.query(SurplusRequest).filter(
        SurplusRequest.listing_id == listing_id,
        SurplusRequest.status.in_(["pending", "approved"])).with_for_update()
    for request in open_requests:
        if request.status == "approved":
            listing.quantity_remaining += request.quantity
        request.status = "cancelled"
    audit(db, user, "listing", listing.id, "cancelled")
    db.commit()
    return present(db, listing)
