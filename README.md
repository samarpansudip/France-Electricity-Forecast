# France Electricity Demand Forecasting (MLOps)

Predicting France's electricity consumption for the next day, and running the model as a small production system.

> Work in progress. This README grows as each phase is finished.

## Why this project

RTE, the French grid operator, has to forecast electricity demand every day to keep supply and demand balanced. Demand in France depends strongly on temperature, because many homes use electric heating. This project builds a forecasting model and compares it with RTE's own day-ahead forecast.

## Data

- **Electricity consumption:** RTE eCO2mix, national consolidated and final data, from the [ODRE open data platform](https://odre.opendatasoft.com/explore/dataset/eco2mix-national-cons-def/)
- **Weather:** temperature data (added in Phase 2)

## Plan

| Phase | What | Status |
|---|---|---|
| 1 | Setup and data download | Done |
| 2 | Data exploration (patterns by hour, day, season, temperature) | In Progress |
| 3 | Models: simple baseline, then gradient boosting; compare with RTE's forecast | |
| 4 | Prediction API with FastAPI and Docker | |
| 5 | Daily pipeline with Airflow, data checks with Great Expectations, PostgreSQL | |
| 6 | Monitoring with Grafana, final results | |

## How to run

```bash
uv sync
uv run python scripts/download_data.py
```

## Author

Sudip Kumar Paudel, MSc Data Science and Analytics, EPITA Paris
[GitHub](https://github.com/samarpansudip) | [LinkedIn](https://www.linkedin.com/in/sudipkumarpaudel/)
