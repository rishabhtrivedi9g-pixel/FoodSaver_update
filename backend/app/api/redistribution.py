
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models.surplus_listing import SurplusListing
from app.db.models.redistribution_record import RedistributionRecord

from app.schemas.redistribution import (
    RedistributionResponse
)


router = APIRouter(
    prefix="/redistribution",
    tags=["Redistribution"]
)


@router.get(
    "/listing/{listing_id}",
    response_model=list[RedistributionResponse]
)
def get_redistribution_history(
    listing_id: int,
    db: Session = Depends(get_db)
):
    listing = db.query(SurplusListing).filter(
        SurplusListing.id == listing_id
    ).first()

    if listing is None:
        raise HTTPException(
            status_code=404,
            detail="Surplus listing not found."
        )

    return (
        db.query(RedistributionRecord)
        .filter(
            RedistributionRecord.surplus_listing_id == listing_id
        )
        .order_by(RedistributionRecord.distributed_at.desc())
        .all()
    )
