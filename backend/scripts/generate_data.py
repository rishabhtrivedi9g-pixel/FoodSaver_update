
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

# Food consumption assumptions (kg per person)
foods = {
    "Rice": 0.22,
    "Dal": 0.12,
    "Roti": 0.10,
    "Paneer": 0.08,
    "Vegetables": 0.10
}

meal_types = ["breakfast", "lunch", "dinner"]

records = []

start_date = date.today() - timedelta(days=89)

for day in range(90):
    meal_date = start_date + timedelta(days=day)

    for meal_type in meal_types:

        expected_attendance = random.randint(80, 150)

        actual_attendance = int(
            expected_attendance * random.uniform(0.85, 1.05)
        )

        for food_name, consumption_rate in foods.items():

            # Quantity prepared before the meal
            buffer = random.uniform(1.05, 1.20)

            prepared_quantity = (
                expected_attendance * consumption_rate * buffer
            )

            # Simulated actual consumption
            popularity = random.uniform(0.85, 1.10)

            consumed_quantity = (
                actual_attendance * consumption_rate * popularity
            )

            leftover = max(
                0,
                prepared_quantity - consumed_quantity
            )

            leftover = min(leftover, prepared_quantity)

            records.append({
                "meal_date": meal_date.isoformat(),
                "meal_type": meal_type,
                "weekday": meal_date.weekday(),
                "food_name": food_name,
                "expected_attendance": expected_attendance,
                "actual_attendance": actual_attendance,
                "prepared_quantity": round(prepared_quantity, 2),
                "actual_leftover": round(leftover, 2),
                "data_source": "synthetic"
            })


# Save records to CSV
output_dir = Path("data")
output_dir.mkdir(exist_ok=True)

output_file = output_dir / "synthetic_meal_records.csv"

with output_file.open("w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=records[0].keys()
    )

    writer.writeheader()
    writer.writerows(records)

print("Synthetic data generated successfully!")
print("Total records:", len(records))
print("Saved to:", output_file)
