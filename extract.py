"""
EXTRACT step of the ETL pipeline.
Gets hourly weather data for Pakistani cities from the free Open-Meteo API
and saves the raw response as a JSON file (a "raw data" backup).
"""
import json
from datetime import datetime
from pathlib import Path

import requests

API_URL = "https://api.open-meteo.com/v1/forecast"

# City name -> (latitude, longitude)
CITIES = {
    "Lahore": (31.5497, 74.3436),
    "Karachi": (24.8607, 67.0011),
    "Islamabad": (33.6844, 73.0479),
}

RAW_DIR = Path("data/raw")


def fetch_city_weather(city, lat, lon):
    """Call the API for one city and return the JSON data."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        "timezone": "Asia/Karachi",
        "past_days": 1,      # yesterday
        "forecast_days": 1,  # today
    }
    response = requests.get(API_URL, params=params, timeout=30)
    response.raise_for_status()  # stop if the API returns an error
    data = response.json()
    data["city"] = city
    return data


def extract():
    """Fetch all cities, save the raw data, and return it."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    results = []

    for city, (lat, lon) in CITIES.items():
        print(f"Fetching weather for {city}...")
        try:
            results.append(fetch_city_weather(city, lat, lon))
        except requests.RequestException as error:
            print(f"  Failed for {city}: {error}")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    raw_file = RAW_DIR / f"weather_raw_{stamp}.json"
    raw_file.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Saved raw data to {raw_file}")
    return results


if __name__ == "__main__":
    data = extract()
    for item in data:
        print(item["city"], "->", len(item["hourly"]["time"]), "hourly readings")
        