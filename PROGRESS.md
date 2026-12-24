# PROGRESS - France Electricity Forecasting

## About me
- MSc Data Science and Analytics student, EPITA Paris
- BSc Physics, Mathematics and Statistics, Tribhuvan University, Nepal
- Level: Beginner in coding | Windows, uv, Git, VS Code
- GitHub: samarpansudip

## Project
Forecast France's next-day electricity consumption from RTE eCO2mix open data and weather data, then run it as a small production system (FastAPI, Docker, Airflow, Great Expectations, PostgreSQL, Grafana).

## Phase checklist
- [x] 1 Setup and data
- [x] 2 Exploration
- [x] 3 Models
- [x] 4 API and Docker
- [x] 5 Pipeline (Airflow, data checks, PostgreSQL)
- [x] 6 Monitoring and finish

## Session log
### 2026-12-11
- Did: Planned the project, set up uv and Git, downloaded RTE eCO2mix data
- Learned: how uv creates a project environment and how a first Git commit and push works.
- Next: install tools, run scripts/download_data.py, first commit and push to GitHub

### 2026-12-16
- Fixed VS Code kernel: open the project root folder and use the .venv Python
- Step 3: scatter plot of daily consumption vs temperature, a hockey-stick shape (heating on cold days, flat around 15-18 °C, small air-conditioning rise when hot)
- Step 4: fitted a line on cold weekdays (< 15 °C, 1314 days, without 2020-2021): about 2,392 MW more per 1 °C colder
- Learned: consumption rises ~2,400 MW per °C of cold (electric heating); raw data stays out of Git via .gitignore.
- Checked thresholds 12/15/18 °C: slope stays 2,176 to 2,392 MW/°C, so the result is robust. Kept 15 °C.
- Phase 2 done: consumption rises ~2,400 MW per °C of cold. RTE baseline to beat: 2.67% error.

### 2026-12-16 (Phase 3)
- Built 02_models.ipynb: half-hourly table with calendar, holiday, temperature and lag features
- Baseline (same time last week): 6.45% error on 2025
- LightGBM: 2.39% on 2024, 2.49% on 2025 (RTE: 2.68%, but my model uses real temperature)
- Fixed a daylight-saving bug: lags use 168h/48h, not 7D/2D
- Next: Phase 4, save the model and serve forecasts with FastAPI

### 2026-12-18 (Phase 4, end)
- Added input checks: temperature between -30 and 50, and day inside the history window (422 error otherwise).
- Wrote 4 pytest tests (health, plausible forecast, bad temperature, bad day). All pass.
- Packaged the API in Docker (python:3.12-slim, libgomp1 for LightGBM). The container gives the same forecast as my PC.
- Learned: the model needs the same features and the same order in training and in the API; always test with bad inputs.
- Next: Phase 5, a pipeline (Airflow, data checks, PostgreSQL) that keeps history.csv fresh.

### 2026-12-24 (Phase 5)
- Ran PostgreSQL 15 with Docker Compose (host port 5433, password in .env, not in Git).
- scripts/load_history.py: creates table `consumption` and loads history.csv (1,008 rows). Safe to run twice (primary key + ON CONFLICT).
- scripts/check_data.py: 4 Great Expectations checks (no nulls, unique timestamps, consumption between 20,000 and 100,000 MW). Tested on good data (pass) and on bad data I made on purpose (fail, exit code 1).
- Airflow DAG in Docker (UI on port 8081): download >> check >> load, daily. A failed check stops the load.
- Learned: a primary key on the timestamp prevents duplicates; ports on one PC can clash, so I mapped 5433 and 8081; containers talk by service name.

### 2026-12-24 (Phase 6, end)
- Grafana in docker-compose (port 3001), set up from files: PostgreSQL datasource + dashboard.
- scripts/make_forecast.py: temperature from Open-Meteo (mean of 6 cities), recent consumption from PostgreSQL, LightGBM forecast saved in table `forecasts`. Added as the 4th Airflow task (download >> check >> load >> forecast).
- Dashboard shows actual vs forecast (1.3 to 2.4% error on 21-23 Dec).
- Learned: lag features need enough history in the database (first run had 24% error with only 3 days of data); always compare forecasts with real values.
- Rewrote README with dashboard screenshot, results, how it works and run instructions.
- Project complete. Optional next: store the daily error in a table and add a Grafana alert above 4%.
