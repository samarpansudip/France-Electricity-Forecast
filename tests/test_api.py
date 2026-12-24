from fastapi.testclient import TestClient

from app.main import app
from app.predictor import FIRST_DAY

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_gives_plausible_forecast():
    response = client.post("/predict", json={"day": FIRST_DAY.isoformat(), "temp": 15})
    assert response.status_code == 200
    body = response.json()
    assert len(body["half_hourly_mw"]) == 48
    assert 25_000 < body["mean_mw"] < 80_000


def test_predict_refuses_impossible_temperature():
    response = client.post("/predict", json={"day": FIRST_DAY.isoformat(), "temp": 500})
    assert response.status_code == 422


def test_predict_refuses_day_outside_history():
    response = client.post("/predict", json={"day": "2020-01-01", "temp": 15})
    assert response.status_code == 422
