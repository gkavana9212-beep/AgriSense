

import pandas as pd
import pickle
import os

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# Load dataset
data = pd.read_csv("data/Crop_recommendation.csv")

# Separate input and output
X = data.drop("label", axis=1)
y = data["label"]

# Divide dataset into training and testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Create Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# Train model
model.fit(X_train, y_train)

# Test model
predictions = model.predict(X_test)

# Calculate accuracy
accuracy = accuracy_score(y_test, predictions)

print("===== AGRISENSE MODEL RESULTS =====")
print("Model Accuracy:", accuracy * 100, "%")
print("\nClassification Report:")
print(classification_report(y_test, predictions))

# Create models folder if it doesn't exist
os.makedirs("models", exist_ok=True)

# Save trained model
with open("models/crop_model.pkl", "wb") as file:
    pickle.dump(model, file)

print("\nAgriSense model saved successfully!")
