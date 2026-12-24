from datetime import date

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.predictor import FIRST_DAY, LAST_DAY, forecast_day

app = FastAPI(title="France electricity forecast")


class PredictRequest(BaseModel):
    day: date
    temp: float = Field(ge=-30, le=50)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(request: PredictRequest):
    if not FIRST_DAY <= request.day <= LAST_DAY:
        raise HTTPException(
            status_code=422,
            detail=f"day must be between {FIRST_DAY} and {LAST_DAY}",
        )
    forecast = forecast_day(request.day, request.temp)
    return {
        "day": request.day,
        "mean_mw": round(float(forecast.mean())),
        "half_hourly_mw": [round(float(v)) for v in forecast],
    }
