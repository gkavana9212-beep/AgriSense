
import pandas as pd

file = "data/price_model_crop_evaluation.csv"
df = pd.read_csv(file)

df["Error_Percent"] = (
    df["Model_MAE"] / df["Actual_Median"] * 100
)

df["Improvement_Percent"] = (
    (df["Baseline_MAE"] - df["Model_MAE"])
    / df["Baseline_MAE"] * 100
)

reliable = df[
    (df["Test_Records"] >= 50)
    & (df["Error_Percent"] <= 20)
    & (df["Improvement_Percent"] >= 10)
].copy()

reliable = reliable.sort_values("Error_Percent")

print("\n========== PROMISING CROPS ==========")

if reliable.empty:
    print("No crops currently satisfy all three conditions.")
else:
    print(
        reliable[
            [
                "Crop",
                "Test_Records",
                "Actual_Median",
                "Model_MAE",
                "Error_Percent",
                "Improvement_Percent",
            ]
        ].to_string(index=False)
    )

reliable.to_csv(
    "data/reliable_price_crops.csv",
    index=False
)

print("\nSaved: data/reliable_price_crops.csv")
print("Number of promising crops:", len(reliable))
