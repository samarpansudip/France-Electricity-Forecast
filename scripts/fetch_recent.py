"""Download the last few days of national consumption from ODRE (RTE real-time data)."""

from datetime import datetime, timedelta, timezone

import pandas as pd
import requests

URL = (
    "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/"
    "eco2mix-national-tr/exports/json"
)


def fetch_recent(days=3):
    since = datetime.now(timezone.utc) - timedelta(days=days)
    params = {
        "select": "date_heure,consommation",
        # the newest rows have no consumption yet, so skip empty values
        "where": f"consommation is not null and date_heure >= '{since:%Y-%m-%dT%H:%M:%SZ}'",
        "order_by": "date_heure",
    }
    response = requests.get(URL, params=params, timeout=120)
    response.raise_for_status()
    df = pd.DataFrame(response.json())
    # the real-time data has a value every 15 min, my history.csv has every 30 min
    times = pd.to_datetime(df["date_heure"], utc=True)
    return df[times.dt.minute.isin([0, 30])].reset_index(drop=True)


if __name__ == "__main__":
    df = fetch_recent()
    print(df.shape)
    print(df.tail(3))
