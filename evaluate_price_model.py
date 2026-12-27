
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OrdinalEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

print("Loading data...")

df = pd.read_csv(
    "data/karnataka_mandi_prices_2024_2026.csv",
    parse_dates=["Arrival_Date"]
)

df = df.dropna(
    subset=["Commodity", "District", "Market", "Arrival_Date", "Modal_Price"]
)
df = df[df["Modal_Price"] > 0].copy()

def make_features(data):
    day = data["Arrival_Date"].dt.day_of_year

    return pd.DataFrame({
        "Commodity": data["Commodity"],
        "District": data["District"],
        "Market": data["Market"],
        "year": data["Arrival_Date"].dt.year,
        "month": data["Arrival_Date"].dt.month,
        "day_of_year": day,
        "season_sin": np.sin(2 * np.pi * day / 365.25),
        "season_cos": np.cos(2 * np.pi * day / 365.25),
    })

train = df[df["Arrival_Date"] < "2026-01-01"].copy()
test = df[df["Arrival_Date"] >= "2026-01-01"].copy()

categorical = ["Commodity", "District", "Market"]
numerical = [
    "year", "month", "day_of_year", "season_sin", "season_cos"
]

preprocessor = ColumnTransformer([
    ("categories", OrdinalEncoder(
        handle_unknown="use_encoded_value",
        unknown_value=-1
    ), categorical),
    ("numbers", "passthrough", numerical)
])

model = Pipeline([
    ("preprocessor", preprocessor),
    ("regressor", HistGradientBoostingRegressor(
        max_iter=150,
        learning_rate=0.08,
        max_leaf_nodes=31,
        l2_regularization=1.0,
        random_state=42
    ))
])

print("Training evaluation model...")
model.fit(make_features(train), np.log1p(train["Modal_Price"]))

print("Predicting 2026 prices...")

predictions = np.maximum(
    0,
    np.expm1(model.predict(make_features(test)))
)

test["Predicted_Price"] = predictions

# Baseline: median historical price for each crop
crop_medians = train.groupby("Commodity")["Modal_Price"].median()

test["Baseline_Price"] = (
    test["Commodity"].map(crop_medians)
)

results = []

for crop, group in test.groupby("Commodity"):
    if len(group) < 30 or group["Baseline_Price"].isna().any():
        continue

    actual = group["Modal_Price"]
    predicted = group["Predicted_Price"]
    baseline = group["Baseline_Price"]

    results.append({
        "Crop": crop,
        "Test_Records": len(group),
        "Actual_Median": round(actual.median(), 2),
        "Model_MAE": round(mean_absolute_error(actual, predicted), 2),
        "Baseline_MAE": round(mean_absolute_error(actual, baseline), 2),
    })

result_df = pd.DataFrame(results)
result_df = result_df.sort_values("Model_MAE")

print("\nBEST 15 CROPS:")
print(result_df.head(15).to_string(index=False))

print("\nWORST 15 CROPS:")
print(result_df.tail(15).to_string(index=False))

result_df.to_csv("data/price_model_crop_evaluation.csv", index=False)

print("\nSaved: data/price_model_crop_evaluation.csv")
