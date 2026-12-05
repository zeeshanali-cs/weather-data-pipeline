"""
TRANSFORM step of the ETL pipeline.
Turns raw API JSON into a clean Pandas DataFrame ready for the database.
"""
import pandas as pd

from extract import extract


def raw_to_dataframe(raw_data):
    """Convert the raw API response (list of cities) into one table."""
    frames = []
    for item in raw_data:
        hourly = item["hourly"]
        frames.append(pd.DataFrame({
            "city": item["city"],
            "latitude": item["latitude"],
            "longitude": item["longitude"],
            "reading_time": pd.to_datetime(hourly["time"]),
            "temperature_c": hourly["temperature_2m"],
            "humidity_pct": hourly["relative_humidity_2m"],
            "wind_speed_kmh": hourly["wind_speed_10m"],
            "weather_code": hourly["weather_code"],
        }))
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def transform(raw_data):
    """Clean the data and return a DataFrame ready to load."""
    df = raw_to_dataframe(raw_data)
    if df.empty:
        print("Transform: no data received")
        return df

    rows_in = len(df)

    # 1. Keep only real readings (remove future forecast hours)
    now_pk = pd.Timestamp.now(tz="Asia/Karachi").tz_localize(None)
    df = df[df["reading_time"] <= now_pk]

    # 2. Remove rows with missing temperature
    df = df.dropna(subset=["temperature_c"])

    # 3. Remove impossible values (data quality checks)
    df = df[
        df["temperature_c"].between(-50, 60)
        & df["humidity_pct"].between(0, 100)
        & (df["wind_speed_kmh"] >= 0)
    ]

    # 4. Remove duplicates (same city + same hour)
    df = df.drop_duplicates(subset=["city", "reading_time"])

    # 5. Fix data types and round numbers
    df = df.assign(
        temperature_c=df["temperature_c"].round(2),
        wind_speed_kmh=df["wind_speed_kmh"].round(2),
        humidity_pct=df["humidity_pct"].astype(int),
        weather_code=df["weather_code"].astype(int),
    )

    df = df.sort_values(["city", "reading_time"]).reset_index(drop=True)
    print(f"Transform: {rows_in} rows in -> {len(df)} clean rows out")
    return df


if __name__ == "__main__":
    clean = transform(extract())
    print()
    print(clean.head(10))
    print()
    print("Average temperature per city:")
    print(clean.groupby("city")["temperature_c"].mean().round(1))
    