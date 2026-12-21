
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Paths
BACKEND_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BACKEND_DIR / "data" / "ml_dataset.csv"
OUTPUT_DIR = BACKEND_DIR / "data" / "eda_plots"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")


def load_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}\n"
            "Run prepare_dataset.py first."
        )

    df = pd.read_csv(DATA_PATH)
    return df


def basic_information(df):
    print("\n" + "=" * 55)
    print("1. BASIC DATASET INFORMATION")
    print("=" * 55)

    print("Dataset shape:", df.shape)
    print("\nColumns:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nFirst five records:")
    print(df.head())

    print("\nStatistical summary:")
    print(df.describe(include="all"))


def check_data_quality(df):
    print("\n" + "=" * 55)
    print("2. DATA QUALITY CHECKS")
    print("=" * 55)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate records:", df.duplicated().sum())

    print("\nNegative prepared quantities:",
          (df["prepared_quantity"] < 0).sum())

    print("\nNegative leftover quantities:",
          (df["actual_leftover"] < 0).sum())

    print("\nLeftover greater than prepared:",
          (df["actual_leftover"] > df["prepared_quantity"]).sum())

    print("\nUnique food items:")
    print(df["food_name"].value_counts())

    print("\nMeal type distribution:")
    print(df["meal_type"].value_counts())


def numerical_analysis(df):
    print("\n" + "=" * 55)
    print("3. NUMERICAL ANALYSIS")
    print("=" * 55)

    print("\nAverage leftover:",
          round(df["actual_leftover"].mean(), 2), "kg")

    print("Median leftover:",
          round(df["actual_leftover"].median(), 2), "kg")

    print("Maximum leftover:",
          round(df["actual_leftover"].max(), 2), "kg")

    print("\nAverage leftover by food:")
    print(
        df.groupby("food_name")["actual_leftover"]
        .agg(["mean", "median", "min", "max"])
        .round(2)
    )

    print("\nAverage leftover by meal:")
    print(
        df.groupby("meal_type")["actual_leftover"]
        .agg(["mean", "median", "count"])
        .round(2)
    )


def plot_leftover_distribution(df):
    plt.figure(figsize=(9, 5))

    sns.histplot(
        data=df,
        x="actual_leftover",
        bins=30,
        kde=True
    )

    plt.title("Distribution of Actual Leftover")
    plt.xlabel("Leftover Quantity (kg)")
    plt.ylabel("Frequency")

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "leftover_distribution.png")
    plt.close()


def plot_food_comparison(df):
    plt.figure(figsize=(10, 5))

    sns.barplot(
        data=df,
        x="food_name",
        y="actual_leftover",
        errorbar=None
    )

    plt.title("Average Leftover by Food Item")
    plt.xlabel("Food Item")
    plt.ylabel("Average Leftover (kg)")

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "leftover_by_food.png")
    plt.close()


def plot_meal_comparison(df):
    plt.figure(figsize=(8, 5))

    sns.barplot(
        data=df,
        x="meal_type",
        y="actual_leftover",
        errorbar=None
    )

    plt.title("Average Leftover by Meal Type")
    plt.xlabel("Meal Type")
    plt.ylabel("Average Leftover (kg)")

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "leftover_by_meal.png")
    plt.close()


def plot_prepared_vs_leftover(df):
    plt.figure(figsize=(9, 6))

    sns.scatterplot(
        data=df,
        x="prepared_quantity",
        y="actual_leftover",
        hue="food_name",
        alpha=0.7
    )

    plt.title("Prepared Quantity vs Actual Leftover")
    plt.xlabel("Prepared Quantity (kg)")
    plt.ylabel("Actual Leftover (kg)")

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "prepared_vs_leftover.png")
    plt.close()


def plot_correlation(df):
    numeric_df = df.select_dtypes(include="number")

    plt.figure(figsize=(8, 6))

    sns.heatmap(
        numeric_df.corr(),
        annot=True,
        cmap="coolwarm",
        fmt=".2f"
    )

    plt.title("Feature Correlation")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "correlation_heatmap.png")
    plt.close()


def main():
    print("Loading FoodSaver ML dataset...")

    df = load_data()

    basic_information(df)
    check_data_quality(df)
    numerical_analysis(df)

    print("\nGenerating plots...")

    plot_leftover_distribution(df)
    plot_food_comparison(df)
    plot_meal_comparison(df)
    plot_prepared_vs_leftover(df)
    plot_correlation(df)

    print("\n" + "=" * 55)
    print("EDA COMPLETED SUCCESSFULLY")
    print("=" * 55)

    print("Plots saved in:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
