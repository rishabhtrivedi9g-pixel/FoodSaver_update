from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core import audit, now_ist, require_ngo, require_staff
from app.db.database import get_db
from app.db.models import (FoodItem, MealItem, RecipientPartner, RedistributionRecord,
                           SurplusListing, SurplusRequest, User)
from app.schemas.request import Decision, RequestCreate

ngo = APIRouter(prefix="/ngo", tags=["NGO"])
staff = APIRouter(prefix="/requests", tags=["Requests"])


def bookable():
    return (SurplusListing.status == "available", SurplusListing.safety_verified.is_(True),
            SurplusListing.expires_at > now_ist(), SurplusListing.quantity_remaining > 0)


def rows(db: Session, *filters):
    query = (db.query(SurplusRequest, FoodItem.name, SurplusListing.expires_at, RecipientPartner.name)
             .join(SurplusListing, SurplusListing.id == SurplusRequest.listing_id)
             .join(MealItem, MealItem.id == SurplusListing.meal_item_id)
             .join(FoodItem, FoodItem.id == MealItem.food_id)
             .join(RecipientPartner, RecipientPartner.id == SurplusRequest.recipient_id)
             .filter(*filters).order_by(SurplusRequest.id.desc()).limit(100))
    return [{"id": r.id, "listing_id": r.listing_id, "food_name": food, "recipient": partner,
             "quantity": r.quantity, "unit": "kg", "status": r.status, "note": r.note,
             "created_at": r.created_at, "expires_at": expires} for r, food, expires, partner in query]


def lock(db: Session, request_id: int, recipient_id: int | None = None):
    """Lock the listing first, then the request, so concurrent actions queue up."""
    found = db.query(SurplusRequest.listing_id, SurplusRequest.recipient_id).filter(
        SurplusRequest.id == request_id).first()
    if not found or (recipient_id is not None and found.recipient_id != recipient_id):
        raise HTTPException(404, "Request not found.")
    listing = db.query(SurplusListing).filter(
        SurplusListing.id == found.listing_id).with_for_update().one()
    request = db.query(SurplusRequest).filter(
        SurplusRequest.id == request_id).with_for_update().one()
    return listing, request


def release(listing: SurplusListing, request: SurplusRequest):
    if request.status == "approved":
        listing.quantity_remaining += request.quantity
        if listing.status == "exhausted":
            listing.status = "available"


def cancel(db: Session, request_id: int, user: User, recipient_id: int | None):
    listing, request = lock(db, request_id, recipient_id)
    if request.status not in ("pending", "approved"):
        raise HTTPException(409, f"A {request.status} request cannot be cancelled.")
    release(listing, request)
    request.status = "cancelled"
    audit(db, user, "request", request.id, "cancelled")
    db.commit()
    return {"id": request.id, "status": request.status}


@ngo.get("/listings")
def listings(user: User = Depends(require_ngo), db: Session = Depends(get_db)):
    query = (db.query(SurplusListing, FoodItem.name)
             .join(MealItem, MealItem.id == SurplusListing.meal_item_id)
             .join(FoodItem, FoodItem.id == MealItem.food_id)
             .filter(*bookable()).order_by(SurplusListing.expires_at))
    return [{"id": l.id, "food_name": name, "quantity_remaining": l.quantity_remaining, "unit": "kg",
             "prepared_at": l.prepared_at, "expires_at": l.expires_at} for l, name in query]


@ngo.post("/requests", status_code=201)
def create_request(data: RequestCreate, user: User = Depends(require_ngo), db: Session = Depends(get_db)):
    listing = db.query(SurplusListing).filter(
        SurplusListing.id == data.listing_id, *bookable()).with_for_update().first()
    if not listing:
        raise HTTPException(409, "This food is no longer available.")
    if data.quantity > listing.quantity_remaining:
        raise HTTPException(409, "Quantity exceeds what remains.")
    if db.query(SurplusRequest.id).filter(
            SurplusRequest.listing_id == listing.id, SurplusRequest.status == "pending",
            SurplusRequest.recipient_id == user.recipient_id).first():
        raise HTTPException(409, "You already have a pending request for this food.")
    request = SurplusRequest(listing_id=listing.id, recipient_id=user.recipient_id,
                             quantity=data.quantity, status="pending", created_at=now_ist())
    db.add(request)
    db.flush()
    audit(db, user, "request", request.id, "created")
    db.commit()
    return rows(db, SurplusRequest.id == request.id)[0]


@ngo.get("/requests")
def my_requests(user: User = Depends(require_ngo), db: Session = Depends(get_db)):
    return rows(db, SurplusRequest.recipient_id == user.recipient_id)


@ngo.patch("/requests/{request_id}/cancel")
def ngo_cancel(request_id: int, user: User = Depends(require_ngo), db: Session = Depends(get_db)):
    return cancel(db, request_id, user, user.recipient_id)


@staff.get("")
def all_requests(status: str | None = None, user: User = Depends(require_staff),
                 db: Session = Depends(get_db)):
    return rows(db, *([SurplusRequest.status == status] if status else []))


@staff.patch("/{request_id}/decision")
def decide(request_id: int, data: Decision, user: User = Depends(require_staff),
           db: Session = Depends(get_db)):
    listing, request = lock(db, request_id)
    if request.status != "pending":
        raise HTTPException(409, f"Request is already {request.status}.")
    if data.approved:
        partner = db.get(RecipientPartner, request.recipient_id)
        if (listing.status != "available" or not listing.safety_verified
                or listing.expires_at is None or listing.expires_at <= now_ist()):
            raise HTTPException(409, "Listing is no longer available.")
        if not partner.is_active:
            raise HTTPException(409, "This NGO is suspended.")
        if request.quantity > listing.quantity_remaining:
            raise HTTPException(409, "Not enough quantity remains.")
        listing.quantity_remaining -= request.quantity
        if listing.quantity_remaining == 0:
            listing.status = "exhausted"
    request.status = "approved" if data.approved else "rejected"
    request.note, request.decided_by, request.decided_at = data.note, user.id, now_ist()
    audit(db, user, "request", request.id, request.status, data.note)
    db.commit()
    return {"id": request.id, "status": request.status}


@staff.patch("/{request_id}/collected")
def collected(request_id: int, user: User = Depends(require_staff), db: Session = Depends(get_db)):
    listing, request = lock(db, request_id)
    if request.status != "approved":
        raise HTTPException(409, "Only approved requests can be collected.")
    if listing.expires_at <= now_ist():
        raise HTTPException(409, "Food has expired. Cancel this request.")
    request.status = "collected"
    db.add(RedistributionRecord(surplus_listing_id=listing.id, recipient_id=request.recipient_id,
                                quantity_distributed=request.quantity, status="completed",
                                distributed_at=now_ist()))
    audit(db, user, "request", request.id, "collected")
    db.commit()
    return {"id": request.id, "status": request.status}


@staff.patch("/{request_id}/cancel")
def staff_cancel(request_id: int, user: User = Depends(require_staff), db: Session = Depends(get_db)):
    return cancel(db, request_id, user, None)
