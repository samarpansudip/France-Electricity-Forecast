from pathlib import Path
import joblib
import pandas as pd
from app.features import build_features

BASE = Path(__file__).resolve().parent.parent      # the repo folder

model = joblib.load(BASE / "models" / "lgbm.joblib")

history = pd.read_csv(BASE / "app" / "data" / "history.csv", index_col=0)
history.index = pd.to_datetime(history.index, utc=True).tz_convert("Europe/Paris")
history = history["consommation"]


# the days we can forecast: the lags need 7 days before and 2 days before
FIRST_DAY = (history.index.min() + pd.Timedelta(hours=168)).date()
LAST_DAY = (history.index.max() + pd.Timedelta(hours=48)).date()

def forecast_day(day, temp):
    start = pd.Timestamp(day).tz_localize("Europe/Paris")
    end = (pd.Timestamp(day) + pd.Timedelta(days=1)).tz_localize("Europe/Paris")
    times = pd.date_range(start, end, freq="30min", inclusive="left")
    table = pd.DataFrame({"temp": temp}, index=times)
    features = build_features(table, history)
    return pd.Series(model.predict(features), index=times)