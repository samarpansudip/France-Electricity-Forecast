"""Daily pipeline: download recent consumption, check it, load it into PostgreSQL, then forecast."""

import sys
from datetime import datetime

import pandas as pd
from airflow.sdk import DAG
from airflow.providers.standard.operators.python import PythonOperator

# the project folder is mounted here in docker-compose.yml
sys.path.insert(0, "/opt/airflow/project")

from scripts.check_data import check_data
from scripts.fetch_recent import fetch_recent
from scripts.load_history import load_rows
from scripts.make_forecast import run as run_forecast

TMP_FILE = "/tmp/recent.csv"


def download():
    df = fetch_recent(days=15)  # the model needs the last 7 days as lags
    df.to_csv(TMP_FILE, index=False)
    print(f"Downloaded {len(df)} rows")


def check():
    df = pd.read_csv(TMP_FILE)
    # if a check fails we raise an error, so Airflow stops and the load task never runs
    if not check_data(df):
        raise ValueError("Data checks failed, not loading")


def load():
    df = pd.read_csv(TMP_FILE)
    print(f"Loaded {load_rows(df)} rows")


def forecast():
    run_forecast()


with DAG(
    dag_id="electricity_pipeline",
    start_date=datetime(2026, 12, 1),
    schedule="@daily",
    catchup=False,
) as dag:
    t1 = PythonOperator(task_id="download", python_callable=download)
    t2 = PythonOperator(task_id="check", python_callable=check)
    t3 = PythonOperator(task_id="load", python_callable=load)

    t4 = PythonOperator(task_id="forecast", python_callable=forecast)

    t1 >> t2 >> t3 >> t4
