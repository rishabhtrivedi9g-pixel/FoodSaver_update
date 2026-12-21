from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.food_item import FoodItem
from app.schemas.food import FoodCreate,FoodResponse,FoodUpdate

router=APIRouter(
    prefix='/foods',
    tags=['Foods']
)
@router.post(
    "/",
    response_model=FoodResponse,
    status_code=status.HTTP_201_CREATED
)
def create_food(food:FoodCreate,db:Session=Depends(get_db)):
    existing_food=db.query(FoodItem).filter(FoodItem.name==food.name).first()
    if existing_food:
        raise HTTPException(status_code=409,detail="Food already exists.")
    new_food=FoodItem(
        name=food.name,
        category=food.category,
        unit=food.unit

    )
    db.add(new_food)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,detail="Food already exists.")
    db.refresh(new_food)
    return new_food
@router.get("/",response_model=list[FoodResponse])
def get_all_foods(db:Session=Depends(get_db)):
    foods=db.query(FoodItem).filter(
        FoodItem.is_active==True
    ).all()
    return foods
@router.get('/{food_id}',response_model=FoodResponse)
def get_food_by_id(food_id:int,db:Session=Depends(get_db)):
    food=db.query(FoodItem).filter(FoodItem.id==food_id).first()
    if not food:
        raise HTTPException(status_code=404,detail="Food not found.")
    return food

@router.patch("/{food_id}", response_model=FoodResponse)
def update_food(
    food_id: int,
    food_data: FoodUpdate,
    db: Session = Depends(get_db)
):
    # Find food item
    food = db.query(FoodItem).filter(
        FoodItem.id == food_id
    ).first()

    if not food:
        raise HTTPException(
            status_code=404,
            detail="Food not found"
        )

    # Extract only fields supplied by the user
    update_data = food_data.model_dump(exclude_unset=True)

    # Check duplicate name
    if "name" in update_data and update_data["name"] is not None:
        existing_food = db.query(FoodItem).filter(
            FoodItem.name == update_data["name"],
            FoodItem.id != food_id
        ).first()

        if existing_food:
            raise HTTPException(
                status_code=409,
                detail="Food name already exists"
            )

    # Update fields
    for key, value in update_data.items():
        setattr(food, key, value)

    db.commit()
    db.refresh(food)

    return food
@router.patch("/{food_id}/deactivate",response_model=FoodResponse)
def deactivate_food(food_id:int,db:Session=Depends(get_db)):
    food=db.query(FoodItem).filter(FoodItem.id==food_id).first()
    if not food:
        raise HTTPException(status_code=404,detail="Food not found.")
    food.is_active=False
    db.commit()
    db.refresh(food)
    return food
