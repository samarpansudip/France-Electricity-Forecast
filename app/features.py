import holidays
import pandas as pd

# the order the model was trained with
FEATURES = ["hour", "dayofweek", "month", "dayofyear", "holiday", "temp", "lag_7d", "lag_2d"]

FR_HOLIDAYS = holidays.France(years=range(2012, 2031))


def add_calendar_features(df):
    out = df.copy()
    out["hour"] = out.index.hour + out.index.minute / 60
    out["dayofweek"] = out.index.dayofweek
    out["month"] = out.index.month
    out["dayofyear"] = out.index.dayofyear
    out["holiday"] = [int(d in FR_HOLIDAYS) for d in out.index.date]
    return out