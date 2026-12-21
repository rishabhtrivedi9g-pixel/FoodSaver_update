import os

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, predictions, recipients, redistribution, requests, surplus
from app.api.routes import foods, health, mealitems, meals
from app.core import require_staff
from app.db import models  # noqa: F401  (registers all tables)
from app.db.database import Base, engine

Base.metadata.create_all(bind=engine)  # new tables only; see scripts/migrate.py

app = FastAPI(title="FoodSaver API",
              description="Hostel food waste prediction and redistribution system",
              version="1.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(health.router)
for module in (foods, meals, mealitems, predictions, surplus, recipients, redistribution):
    app.include_router(module.router, prefix="/api/v1", dependencies=[Depends(require_staff)])
for router in (auth.router, requests.ngo, requests.staff):
    app.include_router(router, prefix="/api/v1")
