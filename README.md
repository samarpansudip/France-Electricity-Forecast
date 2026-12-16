# France Electricity Demand Forecasting (MLOps)

Predicting France's electricity consumption for the next day, and running the model as a small production system.

> Work in progress. This README grows as each phase is finished.

## Why this project

RTE, the French grid operator, has to forecast electricity demand every day to keep supply and demand balanced. Demand in France depends strongly on temperature, because many homes use electric heating. This project builds a forecasting model and compares it with RTE's own day-ahead forecast.

## Data

- **Electricity consumption:** RTE eCO2mix, national consolidated and final data, from the [ODRE open data platform](https://odre.opendatasoft.com/explore/dataset/eco2mix-national-cons-def/)
- **Weather:** daily regional temperatures from ODRE (temperature-quotidienne-regionale), averaged over the 13 regions into one French temperature per day

## Plan

| Phase | What | Status |
|---|---|---|
| 1 | Setup and data download | Done |
| 2 | Data exploration (patterns by hour, day, season, temperature) | Done |
| 3 | Models: simple baseline, then gradient boosting; compare with RTE's forecast | Working |
| 4 | Prediction API with FastAPI and Docker | |
| 5 | Daily pipeline with Airflow, data checks with Great Expectations, PostgreSQL | |
| 6 | Monitoring with Grafana, final results | |

## Results so far

- RTE's own day-ahead forecast has an average error of 1,324 MW (2.67%) in 2025. This is the number to beat.
- Consumption rises by about 2,400 MW for every 1 °C of cold. I fitted a line on weekdays below 15 °C, without 2020-2021. The slope is 2,176 to 2,392 MW per °C when the threshold changes between 12 and 18 °C.
- Consumption is flat above about 15 to 18 °C, because heating is off.
- My LightGBM model: 2.49% error on 2025 (baseline 6.45%, RTE 2.68%)

## How to run

```bash
uv sync
uv run python scripts/download_data.py
uv run python scripts/download_temperature.py
```

## Author

Sudip Kumar Paudel, MSc Data Science and Analytics, EPITA Paris
[GitHub](https://github.com/samarpansudip) | [LinkedIn](https://www.linkedin.com/in/sudipkumarpaudel/)
