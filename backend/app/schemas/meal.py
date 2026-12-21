from datetime import date,datetime
from typing import Literal
from pydantic import BaseModel,ConfigDict,Field
class MealCreate(BaseModel):
    meal_date:date
    meal_type:Literal['breakfast','lunch','dinner']
    expected_attendance:int=Field(ge=0)
class MealResponse(BaseModel):
    id:int
    meal_date:date
    meal_type:Literal['breakfast','lunch','dinner']
    expected_attendance:int
    actual_attendance:int|None
    status:str
    created_at:datetime
    model_config=ConfigDict(from_attributes=True)
class MealAttendanceUpdate(BaseModel):
    actual_attendance:int=Field(ge=0)