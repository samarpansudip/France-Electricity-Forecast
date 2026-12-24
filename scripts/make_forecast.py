"""Forecast the next days with the saved model and store them in the table `forecasts`."""

import sys
from pathlib import Path

import joblib
import pandas as pd
import psycopg
import requests

# so that "from app.features import ..." works when the script is started from scripts/ or Airflow
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

from app.features import build_features
from scripts.load_history import get_conn_info

# one big city per area, I average their temperatures (my model was trained on a national mean)
CITIES = {
    "Paris": (48.85, 2.35),
    "Lyon": (45.76, 4.83),
    "Marseille": (43.30, 5.37),
    "Toulouse": (43.60, 1.44),
    "Lille": (50.63, 3.06),
    "Nantes": (47.22, -1.55),
}


def get_temperatures(past_days=3, forecast_days=2):
    """Mean daily temperature in France (average of the cities), as a Series indexed by date."""
    params = {
        "latitude": ",".join(str(lat) for lat, lon in CITIES.values()),
        "longitude": ",".join(str(lon) for lat, lon in CITIES.values()),
        "daily": "temperature_2m_mean",
        "timezone": "Europe/Paris",
        "past_days": past_days,
        "forecast_days": forecast_days,
    }
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast", params=params, timeout=60
    )
    response.raise_for_status()
    per_city = [
        pd.Series(c["daily"]["temperature_2m_mean"], index=c["daily"]["time"])
        for c in response.json()
    ]
    return pd.concat(per_city, axis=1).mean(axis=1)


def read_history(conn):
    """Last 15 days of real consumption from PostgreSQL (the lags need up to 7 days back)."""
    query = """
        SELECT date_heure, consommation FROM consumption
        WHERE date_heure >= now() - interval '15 days'
        ORDER BY date_heure
    """
    with conn.cursor() as cur:
        cur.execute(query)
        rows = cur.fetchall()
    df = pd.DataFrame(rows, columns=["date_heure", "consommation"])
    series = df.set_index("date_heure")["consommation"]
    series.index = pd.to_datetime(series.index, utc=True).tz_convert("Europe/Paris")
    return series


def make_forecast(history, temperatures):
    model = joblib.load(BASE / "models" / "lgbm.joblib")
    results = []
    for day, temp in temperatures.items():
        start = pd.Timestamp(day).tz_localize("Europe/Paris")
        end = (pd.Timestamp(day) + pd.Timedelta(days=1)).tz_localize("Europe/Paris")
        times = pd.date_range(start, end, freq="30min", inclusive="left")
        table = pd.DataFrame({"temp": temp}, index=times)
        features = build_features(table, history)
        results.append(pd.Series(model.predict(features), index=times))
    return pd.concat(results)


def save_forecast(conn, forecast):
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS forecasts (
                date_heure TIMESTAMPTZ PRIMARY KEY,
                forecast   DOUBLE PRECISION,
                made_at    TIMESTAMPTZ DEFAULT now()
            )
            """
        )
        rows = [(t.to_pydatetime(), float(v)) for t, v in forecast.items()]
        cur.executemany(
            """
            INSERT INTO forecasts (date_heure, forecast) VALUES (%s, %s)
            ON CONFLICT (date_heure) DO UPDATE SET forecast = EXCLUDED.forecast, made_at = now()
            """,
            rows,
        )
    conn.commit()
    return len(rows)


def run():
    temperatures = get_temperatures()
    print("Temperatures used:")
    print(temperatures.round(1))
    with psycopg.connect(**get_conn_info()) as conn:
        history = read_history(conn)
        forecast = make_forecast(history, temperatures)
        n = save_forecast(conn, forecast)
    print(f"Saved {n} forecast rows")


if __name__ == "__main__":
    run()
