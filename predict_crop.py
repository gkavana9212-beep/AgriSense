
import pandas as pd
import pickle

with open("models/crop_model.pkl", "rb") as file:
    model = pickle.load(file)


def predict_crop(N, P, K, temperature, humidity, ph, rainfall):

    soil_data = pd.DataFrame([{
        "N": N,
        "P": P,
        "K": K,
        "temperature": temperature,
        "humidity": humidity,
        "ph": ph,
        "rainfall": rainfall
    }])

    soil_data = soil_data[model.feature_names_in_]

    prediction = model.predict(soil_data)

    return prediction[0]


if __name__ == "__main__":

    print("===== AGRISENSE CROP PREDICTION =====")

    N = float(input("Enter Nitrogen value: "))
    P = float(input("Enter Phosphorus value: "))
    K = float(input("Enter Potassium value: "))
    temperature = float(input("Enter Temperature: "))
    humidity = float(input("Enter Humidity: "))
    ph = float(input("Enter Soil pH: "))
    rainfall = float(input("Enter Rainfall: "))

    recommended_crop = predict_crop(
        N, P, K, temperature, humidity, ph, rainfall
    )

    print("\nRecommended Crop:", recommended_crop)
