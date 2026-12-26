
import os
import json
import joblib
import numpy as np
import pandas as pd

from datetime import date

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

MODEL_FILE = os.path.join(DATA_DIR, "mandi_price_model.pkl")
INFO_FILE = os.path.join(DATA_DIR, "mandi_price_model_info.json")
DATA_FILE = os.path.join(DATA_DIR, "karnataka_mandi_prices_2024_2026.csv")
RELIABLE_FILE = os.path.join(DATA_DIR, "reliable_price_crops.csv")

ALLOWED_CROPS = [
    "Cowpea (Lobia/Karamani)",
    "Bengal Gram (Gram)(Whole)",
    "Kulthi (Horse Gram)",
    "Bitter gourd",
    "Arhar (Tur/Red Gram)(Whole)",
    "Ridgeguard (Tori)",
]

# Load model and supporting information once.
model = joblib.load(MODEL_FILE)

with open(INFO_FILE, "r", encoding="utf-8") as file:
    model_info = json.load(file)

reliable_crops = pd.read_csv(RELIABLE_FILE)
market_data = pd.read_csv(DATA_FILE)

market_data["Arrival_Date"] = pd.to_datetime(
    market_data["Arrival_Date"], errors="coerce"
)

market_data = market_data.dropna(
    subset=["Commodity", "District", "Market", "Arrival_Date", "Modal_Price"]
)

START_DATE = pd.Timestamp(model_info["training_start"])
END_DATE = pd.Timestamp(model_info["training_end"])


def get_price_options():
    return {
        "crops": ALLOWED_CROPS,
        "states": ["Karnataka"],
        "markets": sorted(market_data["Market"].unique().tolist()),
        "start_date": str(START_DATE.date()),
        "end_date": str(END_DATE.date()),
    }


def predict_price(crop, state, market, requested_date):
    crop = str(crop).strip()
    state = str(state).strip()
    market = str(market).strip()

    if crop not in ALLOWED_CROPS:
        return {"success": False, "error": "This crop is not enabled for price estimation."}

    if state.lower() != "karnataka":
        return {"success": False, "error": "Currently, the price model supports Karnataka markets only."}

    if not market:
        return {"success": False, "error": "Please enter a mandi market."}

    try:
        selected_date = pd.Timestamp(date.fromisoformat(requested_date))
    except (ValueError, TypeError):
        return {"success": False, "error": "Please select a valid date."}

    if selected_date < START_DATE or selected_date > END_DATE:
        return {
            "success": False,
            "error": (
                f"Only historical dates from {START_DATE.date()} "
                f"to {END_DATE.date()} are supported. "
                "Future forecasts are not available with this dataset."
            ),
        }

    # Match the market name without case sensitivity.
    matching_market = market_data[
        market_data["Market"].str.strip().str.casefold() == market.casefold()
    ]

    if matching_market.empty:
        return {"success": False, "error": "Market not found in the Karnataka dataset."}

    # Confirm that the selected crop has records in this market.
    matching_crop = matching_market[
        matching_market["Commodity"].str.strip().str.casefold() == crop.casefold()
    ]

    if matching_crop.empty:
        return {
            "success": False,
            "error": "No historical records were found for this crop in the selected market.",
        }

    district = matching_crop["District"].mode().iloc[0]

    day_of_year = selected_date.day_of_year

    features = pd.DataFrame([{
        "Commodity": crop,
        "District": district,
        "Market": matching_market["Market"].iloc[0],
        "year": selected_date.year,
        "month": selected_date.month,
        "day_of_year": day_of_year,
        "season_sin": np.sin(2 * np.pi * day_of_year / 365.25),
        "season_cos": np.cos(2 * np.pi * day_of_year / 365.25),
    }])

    predicted_log_price = model.predict(features)[0]
    predicted_price = max(0, float(np.expm1(predicted_log_price)))

    crop_metrics = reliable_crops[
        reliable_crops["Crop"].str.strip().str.casefold() == crop.casefold()
    ]

    metrics = {}

    if not crop_metrics.empty:
        row = crop_metrics.iloc[0]
        metrics = {
            "validation_records": int(row["Test_Records"]),
            "validation_mae": round(float(row["Model_MAE"]), 2),
            "validation_error_percent": round(float(row["Error_Percent"]), 2),
            "baseline_improvement_percent": round(
                float(row["Improvement_Percent"]), 2
            ),
        }

    return {
        "success": True,
        "crop": crop,
        "state": "Karnataka",
        "district": district,
        "market": matching_market["Market"].iloc[0],
        "date": str(selected_date.date()),
        "estimated_price": round(predicted_price, 2),
        "unit": "INR per quintal",
        "model": model_info["model"],
        "training_period": (
            f"{START_DATE.date()} to {END_DATE.date()}"
        ),
        "warning": (
            "Experimental historical model estimate. "
            "This is not a live mandi price or a guaranteed selling price. "
            "The final model was trained on the available historical records."
        ),
        "validation": metrics,
    }
