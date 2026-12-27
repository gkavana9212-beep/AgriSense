import pyarrow.dataset as ds
import pandas as pd
import glob

files = sorted(glob.glob("data/mandi_*.parquet"))
frames = []

for file in files:
    print("Reading:", file)

    dataset = ds.dataset(file, format="parquet")

    table = dataset.to_table(
        columns=[
            "State", "District", "Market", "Commodity",
            "Arrival_Date", "Modal_Price"
        ],
        filter=ds.field("State") == "Karnataka"
    )

    df = table.to_pandas()
    frames.append(df)
    print("Karnataka rows:", len(df))

data = pd.concat(frames, ignore_index=True)

data["Arrival_Date"] = pd.to_datetime(data["Arrival_Date"])
data["Modal_Price"] = pd.to_numeric(data["Modal_Price"], errors="coerce")

data = data.dropna(subset=["Arrival_Date", "Commodity", "Modal_Price"])
data = data[data["Modal_Price"] > 0]

data = data.sort_values(["Commodity", "District", "Market", "Arrival_Date"])

output = "data/karnataka_mandi_prices_2024_2026.csv"
data.to_csv(output, index=False)

print("\nPREPARATION COMPLETE")
print("Total valid records:", len(data))
print("Unique crops:", data["Commodity"].nunique())
print("Date range:", data["Arrival_Date"].min(), "to", data["Arrival_Date"].max())
print("Saved:", output)
