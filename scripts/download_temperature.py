from pathlib import Path

import pandas as pd

from download_data import download  # reuse your Phase 1 function

RAW_DIR = Path("data/raw")
OUTPUT_FILE = RAW_DIR / "temperature_quotidienne_regionale.csv"

URL = (
    "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/"
    "temperature-quotidienne-regionale/exports/csv"
)

if __name__ == "__main__":
    if OUTPUT_FILE.exists():
        print(f"{OUTPUT_FILE} already exists, skipping download.")
    else:
        download(URL, OUTPUT_FILE)

    df = pd.read_csv(OUTPUT_FILE, sep=";")
    print("Shape:", df.shape)
    print("Columns:", df.columns.tolist())
    print(df.head())
