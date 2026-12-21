
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error


# --------------------------------------------------
# 1. PATHS AND CONFIGURATION
# --------------------------------------------------

BACKEND_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BACKEND_DIR / "data" / "ml_dataset.csv"
MODEL_DIR = BACKEND_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "food_leftover_model.pkl"
METRICS_PATH = MODEL_DIR / "training_metrics.json"


# --------------------------------------------------
# 2. LOAD DATASET
# --------------------------------------------------

def load_dataset():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    required_columns = [
        "meal_date",
        "food_name",
        "meal_type",
        "weekday",
        "expected_attendance",
        "prepared_quantity",
        "actual_leftover"
    ]

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    df["meal_date"] = pd.to_datetime(
        df["meal_date"],
        errors="raise"
    )

    df = df.sort_values("meal_date").reset_index(drop=True)

    if df[required_columns].isnull().any().any():
        raise ValueError("Missing values found in required columns.")

    if (df["prepared_quantity"] < 0).any():
        raise ValueError("Negative prepared quantity detected.")

    if (df["actual_leftover"] < 0).any():
        raise ValueError("Negative leftover detected.")

    if (
        df["actual_leftover"] > df["prepared_quantity"]
    ).any():
        raise ValueError("Leftover exceeds prepared quantity.")

    return df


# --------------------------------------------------
# 3. FEATURES AND TARGET
# --------------------------------------------------

def prepare_features(df):

    features = [
        "food_name",
        "meal_type",
        "weekday",
        "expected_attendance",
        "prepared_quantity"
    ]

    target = "actual_leftover"

    X = df[features].copy()
    y = df[target].copy()

    return X, y, features


# --------------------------------------------------
# 4. CHRONOLOGICAL TRAIN TEST SPLIT
# --------------------------------------------------

def split_data(df, X, y):

    unique_dates = sorted(df["meal_date"].unique())

    if len(unique_dates) < 2:
        raise ValueError("At least two distinct dates are required.")

    split_index = int(len(unique_dates) * 0.8)
    split_index = min(split_index, len(unique_dates) - 1)

    split_date = unique_dates[split_index]

    train_mask = df["meal_date"] < split_date
    test_mask = ~train_mask

    X_train = X.loc[train_mask]
    X_test = X.loc[test_mask]

    y_train = y.loc[train_mask]
    y_test = y.loc[test_mask]

    if X_train.empty or X_test.empty:
        raise ValueError("Train or test dataset is empty.")

    print("\nTRAIN TEST SPLIT")
    print("-" * 40)
    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))
    print("Training ends:", df.loc[train_mask, "meal_date"].max())
    print("Testing starts:", df.loc[test_mask, "meal_date"].min())

    return X_train, X_test, y_train, y_test


# --------------------------------------------------
# 5. BUILD PREPROCESSING PIPELINE
# --------------------------------------------------

def build_preprocessor():

    categorical_features = [
        "food_name",
        "meal_type"
    ]

    numerical_features = [
        "weekday",
        "expected_attendance",
        "prepared_quantity"
    ]

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median"))
    ])

    preprocessor = ColumnTransformer([
        ("categorical", categorical_pipeline, categorical_features),
        ("numerical", numerical_pipeline, numerical_features)
    ])

    return preprocessor


# --------------------------------------------------
# 6. EVALUATION METRICS
# --------------------------------------------------

def evaluate_model(name, model, X_test, y_test):

    predictions = model.predict(X_test)

    # Predictions cannot be negative or exceed prepared quantity.
    predictions = np.clip(
        predictions,
        0,
        X_test["prepared_quantity"].to_numpy()
    )

    mae = mean_absolute_error(y_test, predictions)

    rmse = np.sqrt(
        mean_squared_error(y_test, predictions)
    )

    total_actual = y_test.sum()

    wape = (
        np.abs(y_test.to_numpy() - predictions).sum()
        / total_actual * 100
        if total_actual > 0
        else None
    )

    metrics = {
        "model": name,
        "MAE": round(float(mae), 4),
        "RMSE": round(float(rmse), 4),
        "WAPE_percent": round(float(wape), 2) if wape is not None else None
    }

    print(f"\n{name}")
    print("-" * 40)
    print("MAE:", metrics["MAE"], "kg")
    print("RMSE:", metrics["RMSE"], "kg")
    print("WAPE:", metrics["WAPE_percent"], "%")

    return metrics, predictions


# --------------------------------------------------
# 7. TRAIN MODELS
# --------------------------------------------------

def train_models(X_train, y_train):

    preprocessor = build_preprocessor()

    dummy_model = Pipeline([
        ("preprocessor", build_preprocessor()),
        ("regressor", DummyRegressor(strategy="mean"))
    ])

    linear_model = Pipeline([
        ("preprocessor", build_preprocessor()),
        ("regressor", LinearRegression())
    ])

    dummy_model.fit(X_train, y_train)
    linear_model.fit(X_train, y_train)

    return dummy_model, linear_model


# --------------------------------------------------
# 8. MAIN TRAINING FUNCTION
# --------------------------------------------------

def main():

    print("\nFOODSAVER MODEL TRAINING")
    print("=" * 50)

    # Load dataset
    df = load_dataset()

    print("Dataset loaded:", df.shape)

    # Prepare features
    X, y, features = prepare_features(df)

    # Split data
    X_train, X_test, y_train, y_test = split_data(
        df, X, y
    )

    # Train models
    print("\nTraining models...")

    dummy_model, linear_model = train_models(
        X_train, y_train
    )

    # Evaluate models
    dummy_metrics, _ = evaluate_model(
        "DummyRegressor",
        dummy_model,
        X_test,
        y_test
    )

    linear_metrics, linear_predictions = evaluate_model(
        "LinearRegression",
        linear_model,
        X_test,
        y_test
    )

    # Select model based on MAE
    if linear_metrics["MAE"] < dummy_metrics["MAE"]:
        best_model = linear_model
        best_metrics = linear_metrics
        print("\nLinearRegression outperformed the baseline.")
    else:
        best_model = dummy_model
        best_metrics = dummy_metrics
        print("\nLinearRegression did not beat the baseline.")

    # Save model
    joblib.dump(best_model, MODEL_PATH)

    # Save training metadata
    metrics_data = {
        "dataset": DATA_PATH.name,
        "training_records": len(X_train),
        "testing_records": len(X_test),
        "features": features,
        "target": "actual_leftover",
        "selected_model": best_metrics["model"],
        "dummy_metrics": dummy_metrics,
        "linear_metrics": linear_metrics,
        "training_date_range": [
            str(df.loc[df["meal_date"] < df["meal_date"].sort_values().unique()[int(len(df["meal_date"].unique()) * 0.8)], "meal_date"].min().date()),
            str(df.loc[df["meal_date"] < df["meal_date"].sort_values().unique()[int(len(df["meal_date"].unique()) * 0.8)], "meal_date"].max().date())
        ],
        "testing_date_range": [
            str(df.loc[df["meal_date"] >= df["meal_date"].sort_values().unique()[int(len(df["meal_date"].unique()) * 0.8)], "meal_date"].min().date()),
            str(df.loc[df["meal_date"] >= df["meal_date"].sort_values().unique()[int(len(df["meal_date"].unique()) * 0.8)], "meal_date"].max().date())
        ]
    }

    with METRICS_PATH.open("w", encoding="utf-8") as file:
        json.dump(metrics_data, file, indent=4)

    print("\n" + "=" * 50)
    print("TRAINING COMPLETED")
    print("=" * 50)

    print("Selected model:", best_metrics["model"])
    print("Saved model:", MODEL_PATH)
    print("Saved metrics:", METRICS_PATH)

    # Show prediction comparison
    comparison = pd.DataFrame({
        "Actual": y_test.to_numpy(),
        "Predicted": linear_predictions
    })

    print("\nPrediction preview:")
    print(comparison.head(10))


if __name__ == "__main__":
    main()
