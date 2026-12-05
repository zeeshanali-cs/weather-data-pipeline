"""
LOAD step of the ETL pipeline.
Saves the clean DataFrame into MySQL using an UPSERT
(insert new rows, update existing ones, never duplicate).
"""
import os

import mysql.connector
import pandas as pd
from dotenv import load_dotenv

from extract import extract
from transform import transform

load_dotenv()  # reads your password from the .env file

UPSERT_SQL = """
INSERT INTO weather_readings
    (city, latitude, longitude, reading_time,
     temperature_c, humidity_pct, wind_speed_kmh, weather_code)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s) AS new
ON DUPLICATE KEY UPDATE
    temperature_c  = new.temperature_c,
    humidity_pct   = new.humidity_pct,
    wind_speed_kmh = new.wind_speed_kmh,
    weather_code   = new.weather_code
"""


def get_connection():
    """Connect to MySQL using the settings in .env."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )


def to_number(value):
    """Convert to a normal Python float, or None if missing."""
    return None if pd.isna(value) else float(value)


def load(df):
    """Upsert all rows into the weather_readings table."""
    if df.empty:
        print("Load: nothing to load")
        return

    rows = [
        (
            r.city,
            float(r.latitude),
            float(r.longitude),
            r.reading_time.to_pydatetime(),
            to_number(r.temperature_c),
            int(r.humidity_pct),
            to_number(r.wind_speed_kmh),
            int(r.weather_code),
        )
        for r in df.itertuples(index=False)
    ]

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.executemany(UPSERT_SQL, rows)
        conn.commit()
        cursor.execute("SELECT COUNT(*) FROM weather_readings")
        total = cursor.fetchone()[0]
        print(f"Load: sent {len(rows)} rows. Table now has {total} rows in total.")
    finally:
        conn.close()


if __name__ == "__main__":
    load(transform(extract()))
    