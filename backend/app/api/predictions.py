
from functools import lru_cache
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

import joblib
import pandas as pd

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models.meal_session import MealSession
from app.db.models.meal_item import MealItem
from app.db.models.food_item import FoodItem
from app.db.models.prediction_record import PredictionRecord

from app.schemas.prediction import PredictionResponse


router = APIRouter(
    prefix="/predictions",
    tags=["Predictions"]
)

# Model location
BACKEND_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BACKEND_DIR / "models" / "food_leftover_model.pkl"

MODEL_VERSION = "foodsaver-v1"


@lru_cache(maxsize=1)
def load_model():
    """Load the trained ML model."""

    if not MODEL_PATH.exists():
        raise HTTPException(
            status_code=503,
            detail="Trained model not found. Run ml/train.py first."
        )

    try:
        return joblib.load(MODEL_PATH)
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail="Could not load the trained model."
        )


def describe(db: Session, meal_id: int):
    """Latest prediction per meal item, with a warning when it is unreliable."""
    try:
        encoder = load_model().named_steps["preprocessor"].named_transformers_["categorical"]
        known = set(encoder.named_steps["encoder"].categories_[0])
    except (HTTPException, AttributeError, KeyError):
        known = set()
    query = (db.query(PredictionRecord, FoodItem.name)
             .join(MealItem, PredictionRecord.meal_item_id == MealItem.id)
             .join(FoodItem, MealItem.food_id == FoodItem.id)
             .filter(MealItem.meal_id == meal_id, PredictionRecord.model_version == MODEL_VERSION))
    return [{"id": r.id, "meal_item_id": r.meal_item_id, "predicted_leftover": r.predicted_leftover,
             "model_version": r.model_version, "created_at": r.created_at, "food_name": name,
             "warning": None if name in known else "Food not in training data; do not rely on this."}
            for r, name in query]


@router.post(
    "/meal/{meal_id}/generate",
    response_model=list[PredictionResponse]
)
def generate_predictions(
    meal_id: int,
    db: Session = Depends(get_db)
):
    # 1. Check whether meal exists
    meal = db.query(MealSession).filter(
        MealSession.id == meal_id
    ).first()

    if meal is None:
        raise HTTPException(
            status_code=404,
            detail="Meal session not found."
        )

    # 2. Fetch food items belonging to this meal
    meal_items = (
        db.query(MealItem, FoodItem)
        .join(
            FoodItem,
            MealItem.food_id == FoodItem.id
        )
        .filter(MealItem.meal_id == meal_id)
        .all()
    )

    if not meal_items:
        raise HTTPException(
            status_code=400,
            detail="No food items found for this meal."
        )

    existing = {
        record.meal_item_id: record
        for record in db.query(PredictionRecord).filter(
            PredictionRecord.meal_item_id.in_([item.id for item, _ in meal_items]),
            PredictionRecord.model_version == MODEL_VERSION)
    }
    missing = [(item, food) for item, food in meal_items if item.id not in existing]
    if not missing:
        return describe(db, meal_id)
    if any(item.actual_leftover is not None for item, _ in meal_items):
        raise HTTPException(409, "Leftovers are already recorded; predictions are closed.")

    # 3. Load trained model
    model = load_model()

    # 4. Prepare model input
    records = []

    for meal_item, food in missing:
        records.append({
            "food_name": food.name,
            "meal_type": meal.meal_type,
            "weekday": meal.meal_date.weekday(),
            "expected_attendance": meal.expected_attendance,
            "prepared_quantity": float(meal_item.prepared_quantity)
        })

    input_df = pd.DataFrame(records)

    # 5. Generate predictions
    try:
        raw_predictions = model.predict(input_df)
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Prediction failed."
        )

    # 6. Save predictions in database
    try:
        for (meal_item, food), prediction in zip(
            missing,
            raw_predictions
        ):
            prepared_quantity = Decimal(
                str(meal_item.prepared_quantity)
            )

            predicted_quantity = Decimal(
                str(float(prediction))
            )

            # Leftover cannot be negative or exceed prepared quantity
            predicted_quantity = max(
                Decimal("0"),
                min(predicted_quantity, prepared_quantity)
            )

            predicted_quantity = predicted_quantity.quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )

            prediction_record = PredictionRecord(
                meal_item_id=meal_item.id,
                predicted_leftover=predicted_quantity,
                model_version=MODEL_VERSION
            )

            db.add(prediction_record)

        db.commit()
        return describe(db, meal_id)

    except IntegrityError:
        db.rollback()
        return describe(db, meal_id)


@router.get(
    "/meal/{meal_id}",
    response_model=list[PredictionResponse]
)
def get_predictions_by_meal(
    meal_id: int,
    db: Session = Depends(get_db)
):
    # Check meal existence
    meal = db.query(MealSession).filter(
        MealSession.id == meal_id
    ).first()

    if meal is None:
        raise HTTPException(
            status_code=404,
            detail="Meal session not found."
        )

    return describe(db, meal_id)
