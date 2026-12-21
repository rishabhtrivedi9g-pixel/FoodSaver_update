
import sys
import csv
from pathlib import Path
from datetime import date
from decimal import Decimal
from collections import defaultdict

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.db.database import SessionLocal
from app.db.models.food_item import FoodItem
from app.db.models.meal_session import MealSession
from app.db.models.meal_item import MealItem

CSV_PATH = BACKEND_DIR / "data" / "synthetic_meal_records.csv"


def load_data():
    sessions = defaultdict(list)

    with CSV_PATH.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["data_source"] != "synthetic":
                raise ValueError("Non-synthetic record detected")

            meal_date = date.fromisoformat(row["meal_date"])
            meal_type = row["meal_type"]

            prepared = Decimal(row["prepared_quantity"])
            leftover = Decimal(row["actual_leftover"])

            if prepared < 0 or leftover < 0 or leftover > prepared:
                raise ValueError("Invalid quantity detected")

            sessions[(meal_date, meal_type)].append({
                "food_name": row["food_name"],
                "expected_attendance": int(row["expected_attendance"]),
                "actual_attendance": int(row["actual_attendance"]),
                "prepared_quantity": prepared,
                "actual_leftover": leftover
            })

    if not sessions:
        raise ValueError("No records found")

    return sessions


def seed_database():
    db = SessionLocal()

    try:
        sessions = load_data()

        # Create or retrieve food items
        food_map = {}

        food_names = {
            item["food_name"]
            for items in sessions.values()
            for item in items
        }

        for name in food_names:
            food = db.query(FoodItem).filter(
                FoodItem.name == name
            ).first()

            if food is None:
                food = FoodItem(
                    name=name,
                    unit="kg",
                    is_active=True
                )
                db.add(food)
                db.flush()

            elif not food.is_active:
                raise ValueError(f"Food item {name} is inactive")

            food_map[name] = food.id

        # Create meal sessions and meal items
        new_sessions = 0
        new_items = 0
        skipped_items = 0

        for (meal_date, meal_type), items in sorted(sessions.items()):

            expected = items[0]["expected_attendance"]
            actual = items[0]["actual_attendance"]

            if any(
                item["expected_attendance"] != expected
                or item["actual_attendance"] != actual
                for item in items
            ):
                raise ValueError(
                    f"Inconsistent attendance: {meal_date} {meal_type}"
                )

            meal = db.query(MealSession).filter(
                MealSession.meal_date == meal_date,
                MealSession.meal_type == meal_type
            ).first()

            if meal is None:
                meal = MealSession(
                    meal_date=meal_date,
                    meal_type=meal_type,
                    expected_attendance=expected,
                    actual_attendance=actual
                )
                db.add(meal)
                db.flush()
                new_sessions += 1

            else:
                if (
                    meal.expected_attendance != expected
                    or meal.actual_attendance != actual
                ):
                    raise ValueError(
                        f"Existing session conflicts with CSV: "
                        f"{meal_date} {meal_type}"
                    )

            for item in items:
                food_id = food_map[item["food_name"]]

                existing = db.query(MealItem).filter(
                    MealItem.meal_id == meal.id,
                    MealItem.food_id == food_id
                ).first()

                if existing:
                    # Never silently mix or overwrite existing data
                    if (
                        existing.prepared_quantity != item["prepared_quantity"]
                        or existing.actual_leftover != item["actual_leftover"]
                    ):
                        raise ValueError(
                            f"Existing item conflicts with CSV: "
                            f"{meal_date}, {meal_type}, {item['food_name']}"
                        )

                    skipped_items += 1
                    continue

                db.add(MealItem(
                    meal_id=meal.id,
                    food_id=food_id,
                    prepared_quantity=item["prepared_quantity"],
                    actual_leftover=item["actual_leftover"]
                ))
                new_items += 1

        db.commit()

        print("\nDATABASE SEEDING SUCCESSFUL")
        print("-" * 40)
        print("Food items:", len(food_map))
        print("Meal sessions in CSV:", len(sessions))
        print("New sessions:", new_sessions)
        print("New meal items:", new_items)
        print("Existing items skipped:", skipped_items)

    except Exception as error:
        db.rollback()
        print("SEEDING FAILED:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
