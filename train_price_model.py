
import os
import json
import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OrdinalEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

DATA_FILE = "data/karnataka_mandi_prices_2024_2026.csv"
MODEL_FILE = "data/mandi_price_model.pkl"
INFO_FILE = "data/mandi_price_model_info.json"

print("Loading Karnataka mandi dataset...")

df = pd.read_csv(DATA_FILE, parse_dates=["Arrival_Date"])

df = df.dropna(
    subset=["Commodity", "District", "Market", "Arrival_Date", "Modal_Price"]
)

df = df[df["Modal_Price"] > 0].copy()

# Create date-based features
def create_features(data):
    data = data.copy()

    data["year"] = data["Arrival_Date"].dt.year
    data["month"] = data["Arrival_Date"].dt.month
    data["day_of_year"] = data["Arrival_Date"].dt.day_of_year

    data["season_sin"] = np.sin(
        2 * np.pi * data["day_of_year"] / 365.25
    )
    data["season_cos"] = np.cos(
        2 * np.pi * data["day_of_year"] / 365.25
    )

    return data[
        [
            "Commodity",
            "District",
            "Market",
            "year",
            "month",
            "day_of_year",
            "season_sin",
            "season_cos",
        ]
    ]

features = [
    "Commodity",
    "District",
    "Market",
    "year",
    "month",
    "day_of_year",
    "season_sin",
    "season_cos",
]

categorical = ["Commodity", "District", "Market"]
numerical = [
    "year",
    "month",
    "day_of_year",
    "season_sin",
    "season_cos",
]

print("Preparing chronological training and testing data...")

train_df = df[df["Arrival_Date"] < "2026-01-01"].copy()
test_df = df[df["Arrival_Date"] >= "2026-01-01"].copy()

X_train = create_features(train_df)
y_train = np.log1p(train_df["Modal_Price"].values)

X_test = create_features(test_df)
y_test = test_df["Modal_Price"].values

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categories",
            OrdinalEncoder(
                handle_unknown="use_encoded_value",
                unknown_value=-1
            ),
            categorical,
        ),
        ("numbers", "passthrough", numerical),
    ]
)

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "regressor",
            HistGradientBoostingRegressor(
                max_iter=150,
                learning_rate=0.08,
                max_leaf_nodes=31,
                l2_regularization=1.0,
                random_state=42,
            ),
        ),
    ]
)

print("\nTraining model on 2024 and 2025 records...")
model.fit(X_train, y_train)

print("Evaluating on unseen 2026 records...")

predictions = np.expm1(model.predict(X_test))
predictions = np.maximum(predictions, 0)

mae = mean_absolute_error(y_test, predictions)
rmse = np.sqrt(mean_squared_error(y_test, predictions))
r2 = r2_score(y_test, predictions)

print("\n========== TEST RESULTS ==========")
print("Training records:", len(train_df))
print("Testing records:", len(test_df))
print("MAE: Rs.", round(mae, 2), "per quintal")
print("RMSE: Rs.", round(rmse, 2), "per quintal")
print("R2 Score:", round(r2, 4))

print("\nRetraining final model on all available records...")

X_all = create_features(df)
y_all = np.log1p(df["Modal_Price"].values)

model.fit(X_all, y_all)

os.makedirs("data", exist_ok=True)

joblib.dump(model, MODEL_FILE)

info = {
    "training_records": int(len(df)),
    "training_start": str(df["Arrival_Date"].min().date()),
    "training_end": str(df["Arrival_Date"].max().date()),
    "commodities": sorted(df["Commodity"].unique().tolist()),
    "districts": sorted(df["District"].unique().tolist()),
    "markets": sorted(df["Market"].unique().tolist()),
    "model": "HistGradientBoostingRegressor",
    "validation": {
        "test_year": 2026,
        "test_records": int(len(test_df)),
        "mae": float(mae),
        "rmse": float(rmse),
        "r2": float(r2),
    },
}

with open(INFO_FILE, "w", encoding="utf-8") as file:
    json.dump(info, file, indent=4)

print("\n========== MODEL SAVED ==========")
print("Model:", MODEL_FILE)
print("Information:", INFO_FILE)
print("Price prediction model training completed!")
