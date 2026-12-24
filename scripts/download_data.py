"""
Step 1: download France's national electricity consumption data (RTE eCO2mix).

Source: ODRE open data platform (RTE), dataset "eco2mix-national-cons-def"
(consolidated and final national data, a value every 15-30 minutes).

Run from the project folder:
    uv run python scripts/download_data.py
"""

from pathlib import Path

import pandas as pd
import requests

# Where the file will be saved
RAW_DIR = Path("data/raw")
OUTPUT_FILE = RAW_DIR / "eco2mix_national_cons_def.csv"

# Export the whole dataset as CSV (French local time)
URL = (
    "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/"
    "eco2mix-national-cons-def/exports/csv"
    "?timezone=Europe%2FParis"
)


def download(url: str, output_file: Path) -> None:
    """Download a large file in small pieces so it does not fill the memory."""
    output_file.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading from {url}")
    with requests.get(url, stream=True, timeout=300) as response:
        response.raise_for_status()  # stop with an error if the server says no
        with open(output_file, "wb") as f:
            for chunk in response.iter_content(
                chunk_size=1024 * 1024
            ):  # 1 MB at a time
                f.write(chunk)
    size_mb = output_file.stat().st_size / 1e6
    print(f"Saved to {output_file} ({size_mb:.1f} MB)")


def quick_look(csv_file: Path) -> None:
    """Print the basic shape of the data, so we know what we downloaded."""
    df = pd.read_csv(csv_file, sep=";")  # this platform uses ; as separator
    print("\nNumber of rows and columns:", df.shape)
    print("\nColumn names:")
    for col in df.columns:
        print("  -", col)
    print("\nFirst 5 rows:")
    print(df.head())


if __name__ == "__main__":
    if OUTPUT_FILE.exists():
        print(f"{OUTPUT_FILE} already exists, skipping download.")
    else:
        download(URL, OUTPUT_FILE)
    quick_look(OUTPUT_FILE)
