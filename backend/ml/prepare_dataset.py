
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

# Add backend directory to Python path
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.db.database import SessionLocal
from app.db.models.food_item import FoodItem
from app.db.models.meal_session import MealSession
from app.db.models.meal_item import MealItem


def prepare_dataset():
    db: Session = SessionLocal()

    try:
        # Join the three database tables
        results = (
            db.query(
                MealSession.meal_date,
                MealSession.meal_type,
                MealSession.expected_attendance,
                MealItem.prepared_quantity,
                MealItem.actual_leftover,
                FoodItem.name.label("food_name")
            )
            .join(
                MealItem,
                MealSession.id == MealItem.meal_id
            )
            .join(
                FoodItem,
                MealItem.food_id == FoodItem.id
            )
            .filter(MealItem.actual_leftover.isnot(None))
            .order_by(MealSession.meal_date.asc())
            .all()
        )

        if not results:
            raise ValueError("No meal records found in database.")

        # Convert database results into a DataFrame
        df = pd.DataFrame([
            {
                "meal_date": row.meal_date,
                "meal_type": row.meal_type,
                "food_name": row.food_name,
                "weekday": row.meal_date.weekday(),
                "expected_attendance": row.expected_attendance,
                "prepared_quantity": float(row.prepared_quantity),
                "actual_leftover": float(row.actual_leftover)
            }
            for row in results
        ])

        # Validate extracted data
        if df.isnull().any().any():
            raise ValueError("Missing values found in extracted dataset.")

        if (df["actual_leftover"] < 0).any():
            raise ValueError("Negative leftover quantity detected.")

        if (df["prepared_quantity"] < df["actual_leftover"]).any():
            raise ValueError("Leftover exceeds prepared quantity.")

        # Save dataset
        output_dir = BACKEND_DIR / "data"
        output_dir.mkdir(parents=True, exist_ok=True)

        output_file = output_dir / "ml_dataset.csv"
        df.to_csv(output_file, index=False)

        print("\nDATASET PREPARATION SUCCESSFUL")
        print("-" * 40)
        print("Total records:", len(df))
        print("Unique food items:", df["food_name"].nunique())
        print("Unique meal sessions:", df[["meal_date", "meal_type"]].drop_duplicates().shape[0])
        print("Columns:", list(df.columns))
        print("Saved to:", output_file)

        print("\nDataset preview:")
        print(df.head())

    except Exception as error:
        print("DATASET PREPARATION FAILED:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    prepare_dataset()
