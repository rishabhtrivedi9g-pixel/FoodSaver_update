from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.meal_session import MealSession
from app.core import now_ist
from app.schemas.meal import MealCreate,MealResponse,MealAttendanceUpdate
router=APIRouter(prefix='/meals',tags=['Meals'])
@router.post("/",response_model=MealResponse,status_code=status.HTTP_201_CREATED)
def create_meal(meal:MealCreate,db:Session=Depends(get_db)):
    existing_meal=db.query(MealSession).filter(MealSession.meal_date==meal.meal_date,MealSession.meal_type==meal.meal_type).first()
    if existing_meal:
        raise HTTPException(status_code=409,detail="Meal session already exists.")
    new_meal=MealSession(
        meal_date=meal.meal_date,
        meal_type=meal.meal_type,
        expected_attendance=meal.expected_attendance
    )
    try:
        db.add(new_meal)
        db.commit()
        db.refresh(new_meal)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Meal session already exists for this date and meal type"
        )
    return new_meal
@router.get("/", response_model=list[MealResponse])
def get_all_meals(db: Session = Depends(get_db)):
    meals = db.query(MealSession).order_by(
        MealSession.meal_date.desc()
    ).all()
    return meals
@router.get('/{meal_id}',response_model=MealResponse)
def get_meal_by_id(meal_id:int,db:Session=Depends(get_db)):
    meal=db.query(MealSession).filter(MealSession.id==meal_id).first()
    if not meal:
        raise HTTPException(status_code=404,detail="Meal session not found.")
    return meal
@router.patch('/{meal_id}/attendance',response_model=MealResponse)
def update_meal_attendance(meal_id:int,attendance:MealAttendanceUpdate,db:Session=Depends(get_db)):
    meal=db.query(MealSession).filter(MealSession.id==meal_id).first()
    if not meal:
        raise HTTPException(status_code=404,detail="Meal session not found.")
    if meal.meal_date > now_ist().date():
        raise HTTPException(status_code=409,detail="This meal has not happened yet.")
    meal.actual_attendance = attendance.actual_attendance
    meal.status = "served"
    db.commit()
    db.refresh(meal)
    return meal
