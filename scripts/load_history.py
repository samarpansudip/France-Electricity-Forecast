"""Load a consumption table into the PostgreSQL table `consumption`."""

import os

import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv()  # read the settings from the .env file

CSV_PATH = "app/data/history.csv"


def get_conn_info():
    # From my PC the database is on localhost:5433 (see docker-compose.yml).
    # Inside Docker, docker-compose sets DB_HOST=db and DB_PORT=5432.
    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "5433")),
        "user": os.environ["POSTGRES_USER"],
        "password": os.environ["POSTGRES_PASSWORD"],
        "dbname": os.environ["POSTGRES_DB"],
    }


def load_rows(df):
    """Insert the rows of df, update the ones whose timestamp already exists."""
    with psycopg.connect(**get_conn_info()) as conn:
        with conn.cursor() as cur:
            # date_heure is the primary key, so loading twice never creates duplicates
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS consumption (
                    date_heure   TIMESTAMPTZ PRIMARY KEY,
                    consommation DOUBLE PRECISION
                )
                """
            )
            cur.executemany(
                """
                INSERT INTO consumption (date_heure, consommation)
                VALUES (%s, %s)
                ON CONFLICT (date_heure) DO UPDATE SET consommation = EXCLUDED.consommation
                """,
                df[["date_heure", "consommation"]].itertuples(index=False, name=None),
            )
        conn.commit()
    return len(df)


if __name__ == "__main__":
    df = pd.read_csv(CSV_PATH)
    print(f"Loaded {load_rows(df)} rows")
