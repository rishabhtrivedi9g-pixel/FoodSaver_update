from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from app.db.database import Base
class FoodItem(Base):
    __tablename__="food_items"
    id=Column(Integer,primary_key=True,index=True)
    name=Column(String(120),unique=True,nullable=False)
    category=Column(String(80),nullable=True)
    unit=Column(String(20),nullable=False,server_default='kg')
    is_active=Column(Boolean,default=True,nullable=False)
    created_at=Column(DateTime,server_default=func.now())
