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
- [ ] 3 Models
- [ ] 4 API and Docker
- [ ] 5 Pipeline (Airflow, data checks, PostgreSQL)
- [ ] 6 Monitoring and finish

## Session log
### 2026-12-11
- Did: Planned the project, set up uv and Git, downloaded RTE eCO2mix data
- Learned: how uv creates a project environment and how a first Git commit and push works.
- Next: install tools, run scripts/download_data.py, first commit and push to GitHub

### 2026-12-16
- Fixed VS Code kernel: open the project root folder and use the .venv Python
- Step 3: scatter plot of daily consumption vs temperature, a hockey-stick shape (heating on cold days, flat around 15-18 °C, small air-conditioning rise when hot)
- Step 4: fitted a line on cold weekdays (< 15 °C, 1314 days, without 2020-2021): about 2,392 MW more per 1 °C colder
- Next: build a simple baseline (same weekday last week), then add temperature and calendar features (Phase 3)
- Learned: consumption rises ~2,400 MW per °C of cold (electric heating); raw data stays out of Git via .gitignore.
- Checked thresholds 12/15/18 °C: slope stays 2,176 to 2,392 MW/°C, so the result is robust. Kept 15 °C.
- Phase 2 done: consumption rises ~2,400 MW per °C of cold. RTE baseline to beat: 2.67% error.
