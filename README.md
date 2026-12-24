# France Electricity Demand Forecasting

Forecasting France's electricity consumption for the next day, and running the model as a small production system: a daily pipeline, data checks, a database, an API and a dashboard.

![Dashboard: actual vs forecast consumption](docs/dashboard.png)

*The Grafana dashboard. Green is the real consumption, orange dashed is my model's forecast (including tomorrow, which has no real data yet).*

## Why this project

RTE, the French grid operator, has to forecast electricity demand every day to keep supply and demand balanced. Demand in France depends strongly on temperature, because many homes use electric heating. This project builds a forecasting model and compares it with RTE's own day-ahead forecast.

## Data

- **Electricity consumption:** RTE eCO2mix, national consolidated data for training (from the [ODRE open data platform](https://odre.opendatasoft.com/explore/dataset/eco2mix-national-cons-def/)) and the real-time dataset (`eco2mix-national-tr`) for the daily pipeline
- **Weather:** daily regional temperatures from ODRE for training (averaged over the 13 regions). For the daily forecast I use the [Open-Meteo](https://open-meteo.com/) forecast, averaged over 6 big French cities.

## Results

- RTE's own day-ahead forecast has an average error of 1,324 MW (2.67%) in 2025. This is the number to beat.
- Consumption rises by about 2,400 MW for every 1 °C of cold (weekdays below 15 °C, without 2020-2021). The slope stays between 2,176 and 2,392 MW per °C when the threshold changes between 12 and 18 °C.
- Consumption is flat above about 15 to 18 °C, because heating is off.
- My LightGBM model: **2.49% error on 2025** (simple baseline 6.45%, RTE 2.68%). Note that my model uses the real temperature, while RTE forecasts it.
- In the running pipeline, the daily forecast had an error of 1.3% to 2.4% per day on 21-23 December 2026.

## How it works

```
RTE open data API  -->  Airflow (daily)  -->  PostgreSQL  -->  Grafana dashboard
                        1. download          consumption
                        2. check (Great      forecasts
                           Expectations)
                        3. load
                        4. forecast (LightGBM + Open-Meteo temperature)

Saved model  -->  FastAPI  -->  Docker      (separate API to forecast one day)
```

- **Airflow** runs the DAG `electricity_pipeline` every day: `download >> check >> load >> forecast`. If a data check fails, the load task does not run, so bad data never reaches the database.
- **Great Expectations** checks the new data: no empty values, no duplicate timestamps, and consumption between 20,000 and 100,000 MW.
- **PostgreSQL** stores the real consumption (table `consumption`) and the forecasts (table `forecasts`). The timestamp is the primary key, so running the pipeline twice never creates duplicates.
- **Grafana** reads both tables and draws actual vs forecast. The dashboard is set up from files in `grafana/`, so it is reproducible.
- **FastAPI + Docker** serve the model: `POST /predict` returns the 48 half-hour forecasts of a day.

## Project structure

```
app/          FastAPI app, features, predictor
dags/         Airflow DAG
scripts/      download, check, load and forecast scripts
grafana/      datasource and dashboard files
notebooks/    exploration and models
models/       saved LightGBM model
tests/        API tests (pytest)
```

## How to run

You need Git, [uv](https://docs.astral.sh/uv/) and Docker Desktop.

```bash
git clone https://github.com/samarpansudip/France-Electricity-Forecast
cd France-Electricity-Forecast
uv sync
cp .env.example .env        # then choose a password in .env
```

**1. Data and model** (one time, to train; the saved model is already in `models/`):

```bash
uv run python scripts/download_data.py
uv run python scripts/download_temperature.py
```

**2. Pipeline, database and dashboard:**

```bash
docker compose up -d
```

The first start builds the Airflow image, which takes a few minutes.

| Service | Address | Login |
|---|---|---|
| Airflow | http://localhost:8081 | `admin`, password generated at start (see below) |
| Grafana | http://localhost:3001 | `admin` / `admin` (first login) |
| PostgreSQL | localhost:5433 | from `.env` |

The Airflow password is created at the first start:

```bash
docker compose exec airflow cat /opt/airflow/simple_auth_manager_passwords.json.generated
```

In Airflow, turn on the DAG `electricity_pipeline` and press Trigger. When it is green, open Grafana and the dashboard "France electricity consumption". The DAG downloads the last 15 days each time, so the first run already has enough history for the forecast.

**3. API:**

```bash
docker build -t france-electricity-api .
docker run --rm -p 8000:8000 france-electricity-api
```

Open http://127.0.0.1:8000/docs and try `POST /predict`:

```json
{"day": "2026-08-25", "temp": 20}
```

The API only accepts days covered by `app/data/history.csv`, because the model uses the consumption of 2 and 7 days before.

**Tests:** `uv run pytest`

## Limits and next steps

- Airflow runs in "standalone" mode with SQLite. This is fine for a portfolio project, but a real system would use a PostgreSQL metadata database and separate scheduler and workers.
- The model was trained on the national mean of regional temperatures. The daily forecast uses the average of 6 cities, which is an approximation.
- Holidays and special days (like Christmas Eve) are still the hardest days to forecast.
- Next ideas: store the real error per day in a table and add an alert in Grafana when it goes above 4%.

## Author

Sudip Kumar Paudel, MSc Data Science and Analytics, EPITA Paris
[GitHub](https://github.com/samarpansudip) | [LinkedIn](https://www.linkedin.com/in/sudipkumarpaudel/)
