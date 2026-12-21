from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.meal_item import MealItem
from app.schemas.mealitem import MealItemCreate,MealItemResponse,MealItemLeftoverUpdate
from app.db.models.meal_session import MealSession
from app.db.models.food_item import FoodItem
from app.db.models.surplus_listing import SurplusListing
router = APIRouter(prefix='/meals', tags=['Meals'])
@router.post('/{meal_id}/items',response_model=MealItemResponse,status_code=status.HTTP_201_CREATED)
def add_food_to_meal(meal_id:int,item:MealItemCreate,db:Session=Depends(get_db)):
    meal=db.query(MealSession).filter(MealSession.id==meal_id).first()
    if not meal:
        raise HTTPException(status_code=404,detail="Meal session not found.")
    food=db.query(FoodItem).filter(FoodItem.id==item.food_id).first()
    if food and not food.is_active:
        raise HTTPException(status_code=409,detail="Food item is inactive.")
    if not food:
        raise HTTPException(status_code=404,detail="Food item not found.")
    existing_item=db.query(MealItem).filter(MealItem.meal_id==meal_id,MealItem.food_id==item.food_id).first()
    if existing_item:
        raise HTTPException(status_code=409,detail="Food item already added to this meal session.")
    new_item=MealItem(
        meal_id=meal_id,
        food_id=item.food_id,
        prepared_quantity=item.prepared_quantity
    )
    try:
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Food item already added to this meal session"
        )
    return new_item
@router.get('/{meal_id}/items',response_model=list[MealItemResponse])
def get_meal_items(meal_id:int,db:Session=Depends(get_db)):
    meal=db.query(MealSession).filter(MealSession.id==meal_id).first()
    if not meal:
        raise HTTPException(status_code=404,detail="Meal session not found.")
    items=db.query(MealItem).filter(MealItem.meal_id==meal_id).all()
    return items

@router.patch(
    "/{meal_id}/items/{item_id}/leftover",
    response_model=MealItemResponse
)
def update_leftover(
    meal_id: int,
    item_id: int,
    data: MealItemLeftoverUpdate,
    db: Session = Depends(get_db)
):
    # Check meal existence
    meal = db.query(MealSession).filter(
        MealSession.id == meal_id
    ).first()

    if not meal:
        raise HTTPException(
            status_code=404,
            detail="Meal session not found."
        )

    # Actual attendance must be recorded first
    if meal.actual_attendance is None:
        raise HTTPException(
            status_code=400,
            detail="Record actual attendance before recording leftovers."
        )

    # Find item belonging to this meal
    item = db.query(MealItem).filter(
        MealItem.id == item_id,
        MealItem.meal_id == meal_id
    ).first()

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Meal item not found."
        )

    if db.query(SurplusListing.id).filter(SurplusListing.meal_item_id == item.id).first():
        raise HTTPException(status_code=409, detail="A surplus listing exists, so leftover is locked.")

    # Validate leftover quantity
    if data.actual_leftover > item.prepared_quantity:
        raise HTTPException(
            status_code=422,
            detail="Leftover quantity cannot exceed prepared quantity."
        )

    # Update database
    item.actual_leftover = data.actual_leftover

    db.commit()
    db.refresh(item)

    return item