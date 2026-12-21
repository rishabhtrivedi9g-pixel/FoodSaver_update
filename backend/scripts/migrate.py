"""One-time upgrade of an existing database. Safe to run again. Back up first."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import inspect, text
from app.db import models  # noqa: F401
from app.db.database import Base, engine

Base.metadata.create_all(bind=engine)
inspector = inspect(engine)
columns = {c["name"] for c in inspector.get_columns("surplus_listings")}
names = {i["name"] for i in inspector.get_indexes("prediction_records")}
names |= {c["name"] for c in inspector.get_unique_constraints("prediction_records")}
with engine.begin() as db:
    for column in ("prepared_at", "expires_at"):
        if column not in columns:
            db.execute(text(f"ALTER TABLE surplus_listings ADD COLUMN {column} DATETIME NULL"))
    if "unique_prediction_per_model" not in names:
        # keep the newest prediction of each duplicate group
        db.execute(text("DELETE FROM prediction_records WHERE id NOT IN (SELECT id FROM "
                        "(SELECT MAX(id) AS id FROM prediction_records "
                        "GROUP BY meal_item_id, model_version) AS keep)"))
        db.execute(text("CREATE UNIQUE INDEX unique_prediction_per_model "
                        "ON prediction_records (meal_item_id, model_version)"))
print("Database is up to date.")
