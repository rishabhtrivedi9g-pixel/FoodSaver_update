
import sys
import pandas as pd
from pathlib import Path

# Configuration
FILE_PATH = Path("data/synthetic_meal_records.csv")

EXPECTED_DAYS = 90
EXPECTED_MEALS_PER_DAY = 3
EXPECTED_FOODS_PER_MEAL = 5

MEAL_TYPES = {"breakfast", "lunch", "dinner"}

REQUIRED_COLUMNS = {
    "meal_date",
    "meal_type",
    "weekday",
    "food_name",
    "expected_attendance",
    "actual_attendance",
    "prepared_quantity",
    "actual_leftover",
    "data_source"
}


def load_data():
    """Load and validate the dataset structure."""

    if not FILE_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {FILE_PATH}")

    df = pd.read_csv(FILE_PATH)

    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    return df


def validate_data(df):
    """Perform dataset validation checks."""

    results = {}

    # 1. Missing values
    results["No missing values"] = df.isnull().sum().sum() == 0

    # 2. Duplicate food records
    duplicate_records = df.duplicated(
        subset=["meal_date", "meal_type", "food_name"]
    ).sum()

    results["No duplicate food records"] = duplicate_records == 0

    # 3. Meal type validation
    results["Valid meal types"] = (
        set(df["meal_type"].unique()).issubset(MEAL_TYPES)
    )

    # 4. Data source validation
    results["All records are synthetic"] = (
        df["data_source"].eq("synthetic").all()
    )

    # 5. Quantity validation
    quantity_columns = ["prepared_quantity", "actual_leftover"]

    results["No negative quantities"] = (
        df[quantity_columns].ge(0).all().all()
    )

    results["Leftover does not exceed prepared"] = (
        df["actual_leftover"] <= df["prepared_quantity"]
    ).all()

    # 6. Attendance validation
    results["No negative attendance"] = (
        df[["expected_attendance", "actual_attendance"]]
        .ge(0).all().all()
    )

    # 7. Date and weekday consistency
    dates = pd.to_datetime(df["meal_date"], errors="coerce")

    results["Valid meal dates"] = dates.notna().all()

    results["Correct weekdays"] = (
        dates.dt.weekday.eq(df["weekday"]).all()
        if dates.notna().all() else False
    )

    # 8. Expected number of records
    expected_records = (
        EXPECTED_DAYS *
        EXPECTED_MEALS_PER_DAY *
        EXPECTED_FOODS_PER_MEAL
    )

    results["Correct record count"] = len(df) == expected_records

    # 9. Unique meal sessions
    sessions = df[["meal_date", "meal_type"]].drop_duplicates()

    expected_sessions = EXPECTED_DAYS * EXPECTED_MEALS_PER_DAY

    results["Correct number of sessions"] = (
        len(sessions) == expected_sessions
    )

    # 10. Correct number of food items per meal
    food_counts = df.groupby(
        ["meal_date", "meal_type"]
    )["food_name"].nunique()

    results["Exactly five foods per session"] = (
        food_counts.eq(EXPECTED_FOODS_PER_MEAL).all()
    )

    return results


def display_statistics(df):
    """Display useful dataset statistics."""

    print("\n1. DATASET OVERVIEW")
    print("-" * 45)

    print("Total records:", len(df))
    print("Total columns:", len(df.columns))
    print("Unique meal sessions:",
          df[["meal_date", "meal_type"]].drop_duplicates().shape[0])
    print("Unique food items:", df["food_name"].nunique())

    print("\n2. FOOD-WISE STATISTICS")
    print("-" * 45)

    food_stats = df.groupby("food_name").agg(
        average_prepared=("prepared_quantity", "mean"),
        average_leftover=("actual_leftover", "mean"),
        total_prepared=("prepared_quantity", "sum"),
        total_leftover=("actual_leftover", "sum")
    )

    food_stats["leftover_percentage"] = (
        food_stats["total_leftover"] /
        food_stats["total_prepared"].replace(0, float("nan")) * 100
    )

    print(food_stats.round(2))

    print("\n3. OVERALL STATISTICS")
    print("-" * 45)

    total_prepared = df["prepared_quantity"].sum()
    total_leftover = df["actual_leftover"].sum()

    leftover_percentage = (
        total_leftover / total_prepared * 100
        if total_prepared > 0 else 0
    )

    print("Total prepared:", round(total_prepared, 2), "kg")
    print("Total leftover:", round(total_leftover, 2), "kg")
    print("Overall leftover:", round(leftover_percentage, 2), "%")


def main():
    print("=" * 55)
    print("FOODSAVER DATA VALIDATION")
    print("=" * 55)

    try:
        df = load_data()

        display_statistics(df)

        results = validate_data(df)

        print("\n4. VALIDATION REPORT")
        print("-" * 45)

        for check, passed in results.items():
            status = "PASS" if passed else "FAIL"
            print(f"[{status}] {check}")

        passed_count = sum(results.values())
        total_checks = len(results)

        print("\n" + "=" * 55)
        print(f"RESULT: {passed_count}/{total_checks} CHECKS PASSED")

        if all(results.values()):
            print("DATA VALIDATION PASSED")
        else:
            print("DATA VALIDATION FAILED")

        print("=" * 55)

        return 0 if all(results.values()) else 1

    except (FileNotFoundError, ValueError) as error:
        print(f"\nERROR: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
