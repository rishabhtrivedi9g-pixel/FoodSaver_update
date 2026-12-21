from datetime import datetime
from typing import Literal
from pydantic import BaseModel,ConfigDict,Field,field_validator
class FoodCreate(BaseModel):
    name: str = Field(min_length=1,max_length=120)
    category: str | None = Field(default=None,max_length=80)
    unit: Literal['kg']='kg'
class FoodResponse(BaseModel):
    id:int
    name:str
    category:str|None
    unit:str
    is_active:bool
    created_at:datetime

    model_config=ConfigDict(from_attributes=True)
class FoodUpdate(BaseModel):
    name:str|None=Field(default=None,min_length=1,max_length=120)
    category:str|None=Field(default=None,max_length=80)
    unit:Literal['kg']|None=None

    @field_validator('name','unit')
    @classmethod
    def not_null(cls,value):
        if value is None:
            raise ValueError('cannot be null')
        return value
