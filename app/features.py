import holidays
import pandas as pd

# the order the model was trained with
FEATURES = [
    "hour",
    "dayofweek",
    "month",
    "dayofyear",
    "holiday",
    "temp",
    "lag_7d",
    "lag_2d",
]

FR_HOLIDAYS = holidays.France(years=range(2012, 2031))


def add_calendar_features(df):
    out = df.copy()
    out["hour"] = out.index.hour + out.index.minute / 60
    out["dayofweek"] = out.index.day_of_week
    out["month"] = out.index.month
    out["dayofyear"] = out.index.day_of_year
    out["holiday"] = [int(d in FR_HOLIDAYS) for d in out.index.date]
    return out


def add_lag_features(df, history):
    out = df.copy()
    for name, hours in [("lag_2d", 48), ("lag_7d", 168)]:
        earlier = out.index - pd.Timedelta(hours=hours)
        out[name] = history.reindex(earlier).values
    return out


def build_features(df, history):
    out = add_calendar_features(df)
    out = add_lag_features(out, history)
    return out[FEATURES]
