from datetime import date

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.predictor import forecast_day

app = FastAPI(title="France electricity forecast")


class PredictRequest(BaseModel):
    day: date
    temp: float = Field(ge=-30, le=50)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(request: PredictRequest):
    forecast = forecast_day(request.day, request.temp)
    return {
        "day": request.day,
        "mean_mw": round(float(forecast.mean())),
        "half_hourly_mw": [round(float(v)) for v in forecast],
    }