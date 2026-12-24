import pandas as pd

from scripts.check_data import check_data


def make_table(values):
    times = pd.date_range("2026-01-01", periods=len(values), freq="30min")
    return pd.DataFrame({"date_heure": times.astype(str), "consommation": values})


def test_good_data_passes():
    assert check_data(make_table([50000, 51000, 52000]))


def test_impossible_value_fails():
    assert not check_data(make_table([50000, -5, 52000]))


def test_missing_value_fails():
    assert not check_data(make_table([50000, None, 52000]))
