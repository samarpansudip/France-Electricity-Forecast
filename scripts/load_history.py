"""Load app/data/history.csv into the PostgreSQL table `consumption`."""
import os

import pandas as pd
import psycopg

CSV_PATH = "app/data/history.csv"

# Connection settings: same names as in .env (the host port is 5433, see docker-compose.yml)
conn_info = {
    "host": "localhost",
    "port": 5433,
    "user": os.getenv("POSTGRES_USER", "forecast"),
    "password": os.getenv("POSTGRES_PASSWORD", "forecast_local_pw"),
    "dbname": os.getenv("POSTGRES_DB", "electricity"),
}

df = pd.read_csv(CSV_PATH)

with psycopg.connect(**conn_info) as conn:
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
            df.itertuples(index=False, name=None),
        )
    conn.commit()

print(f"Loaded {len(df)} rows")
