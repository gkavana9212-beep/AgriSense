import pyarrow.dataset as ds
from collections import Counter
import glob

for file in sorted(glob.glob("data/mandi_*.parquet")):
    dataset = ds.dataset(file, format="parquet")

    table = dataset.to_table(
        columns=["State", "Commodity", "Arrival_Date", "Modal_Price"],
        filter=ds.field("State") == "Karnataka"
    )

    print("\nFILE:", file)
    print("KARNATAKA RECORDS:", table.num_rows)

    if table.num_rows:
        dates = table["Arrival_Date"].to_pylist()
        print("DATE RANGE:", min(dates), "to", max(dates))

        crops = Counter(table["Commodity"].to_pylist())
        print("TOP 20 CROPS:")
        for crop, count in crops.most_common(20):
            print(crop, ":", count)
