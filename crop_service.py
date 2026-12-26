"""
AgriSense Crop Recommendation Service
-------------------------------------
Directly reuses the existing `predict_crop.py` module and the trained
Random Forest model (`models/crop_model.pkl`) WITHOUT modifying them.
Also computes genuine summary statistics from `data/Crop_recommendation.csv`.
"""

import os
import pandas as pd
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

# Reuse the existing working prediction module directly
from predict_crop import model, predict_crop

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "Crop_recommendation.csv")

# Cached dataset statistics so pages load quickly
_DATASET_CACHE = None


def get_dataset_summary():
    """Return real summary statistics from Crop_recommendation.csv and the saved model."""
    global _DATASET_CACHE
    if _DATASET_CACHE is not None:
        return _DATASET_CACHE

    df = pd.read_csv(DATA_PATH)
    feature_cols = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

    # Recompute hold-out accuracy matching train_model.py split (read-only!)
    X = df.drop("label", axis=1)
    y = df["label"]
    _, X_test, _, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    test_accuracy = round(float(accuracy_score(y_test, model.predict(X_test)) * 100), 2)

    feature_stats = {}
    for col in feature_cols:
        feature_stats[col] = {
            "min": round(float(df[col].min()), 1),
            "max": round(float(df[col].max()), 1),
            "mean": round(float(df[col].mean()), 1),
            "median": round(float(df[col].median()), 1),
        }

    # Mean N, P, K per crop for genuine analytics chart
    crop_means = (
        df.groupby("label")[["N", "P", "K", "rainfall", "humidity", "temperature", "ph"]]
        .mean()
        .round(1)
        .reset_index()
    )

    # Feature importance from the real trained Random Forest model
    importances = []
    if hasattr(model, "feature_importances_") and hasattr(model, "feature_names_in_"):
        for name, score in zip(model.feature_names_in_, model.feature_importances_):
            importances.append({
                "feature": str(name),
                "importance": round(float(score) * 100, 1),
            })
        importances.sort(key=lambda item: item["importance"], reverse=True)

    _DATASET_CACHE = {
        "row_count": int(len(df)),
        "crop_count": int(df["label"].nunique()),
        "crops": sorted(df["label"].unique().tolist()),
        "model_type": type(model).__name__,
        "n_estimators": int(getattr(model, "n_estimators", 0)),
        "test_accuracy": test_accuracy,
        "features": list(getattr(model, "feature_names_in_", feature_cols)),
        "feature_stats": feature_stats,
        "feature_importances": importances,
        "crop_profiles": crop_means.to_dict(orient="records"),
    }
    return _DATASET_CACHE


def recommend_crop(N, P, K, temperature, humidity, ph, rainfall):
    """
    Call the existing `predict_crop()` function and also return the
    model's top-3 class probabilities from the same Random Forest model.
    """
    primary_crop = str(predict_crop(N, P, K, temperature, humidity, ph, rainfall)).strip().lower()

    top_predictions = []
    confidence = None

    if hasattr(model, "predict_proba") and hasattr(model, "classes_"):
        row = pd.DataFrame([{
            "N": N,
            "P": P,
            "K": K,
            "temperature": temperature,
            "humidity": humidity,
            "ph": ph,
            "rainfall": rainfall,
        }])[model.feature_names_in_]

        probs = model.predict_proba(row)[0]
        ranked = sorted(
            zip(model.classes_, probs),
            key=lambda pair: pair[1],
            reverse=True,
        )[:3]

        for label, prob in ranked:
            pct = round(float(prob) * 100, 1)
            top_predictions.append({"crop": str(label).strip().lower(), "probability": pct})

        if top_predictions:
            confidence = top_predictions[0]["probability"]

    # Compare user inputs against dataset average for the predicted crop
    summary = get_dataset_summary()
    ideal_profile = next(
        (item for item in summary["crop_profiles"] if item["label"].lower() == primary_crop),
        None,
    )

    return {
        "recommended_crop": primary_crop,
        "confidence": confidence,
        "top_predictions": top_predictions,
        "ideal_profile": ideal_profile,
        "model_info": {
            "type": summary["model_type"],
            "n_estimators": summary["n_estimators"],
            "test_accuracy": summary["test_accuracy"],
        },
        "source_note": (
            "Predicted by your existing RandomForestClassifier (models/crop_model.pkl) "
            "via predict_crop.py. NPK and pH values are user/laboratory inputs — no physical NPK sensor is used."
        ),
    }
