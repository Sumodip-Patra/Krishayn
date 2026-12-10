import json
from pathlib import Path
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
METADATA_PATH = BASE_DIR / "ml" / "data" / "crop_metadata.json"
HISTORY_PATH = BASE_DIR / "ml" / "data" / "cache" / "nagpur_history.json"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

TEHSIL_COORDS = {
    "Nagpur": {"lat": 21.1458, "lon": 79.0882},
    "Katol": {"lat": 21.2736, "lon": 78.5858},
    "Ramtek": {"lat": 21.3964, "lon": 79.3256},
    "Umred": {"lat": 20.8536, "lon": 79.3250},
    "Hingna": {"lat": 21.0870, "lon": 78.9630},
    "Savner": {"lat": 21.3880, "lon": 78.9540},
    "Kamptee": {"lat": 21.2250, "lon": 79.1950},
}


def get_tehsil_coords(tehsil: str) -> dict | None:
    for name, coords in TEHSIL_COORDS.items():
        if name.lower() == tehsil.strip().lower():
            return {"tehsil": name, **coords}
    return None


def load_crop_metadata() -> dict:
    if not METADATA_PATH.exists():
        return {}
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_nagpur_history() -> dict:
    if not HISTORY_PATH.exists():
        return {}
    with open(HISTORY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def fetch_14day_forecast(lat: float, lon: float) -> dict:
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "relative_humidity_2m_mean",
        ],
        "forecast_days": 14,
        "timezone": "Asia/Kolkata",
    }
    response = requests.get(FORECAST_URL, params=params, timeout=15)
    response.raise_for_status()
    return response.json()


def build_forecast_days(forecast_json: dict) -> list[dict]:
    daily = forecast_json.get("daily", {})
    times = daily.get("time", [])
    max_temps = daily.get("temperature_2m_max", [])
    min_temps = daily.get("temperature_2m_min", [])
    rains = daily.get("precipitation_sum", [])
    humidities = forecast_json.get("daily", {}).get("relative_humidity_2m_mean", [])

    days = []
    for i in range(len(times)):
        t_max = max_temps[i] if i < len(max_temps) and max_temps[i] is not None else 30.0
        t_min = min_temps[i] if i < len(min_temps) and min_temps[i] is not None else 20.0
        rain_mm = rains[i] if i < len(rains) and rains[i] is not None else 0.0
        hum = humidities[i] if i < len(humidities) and humidities[i] is not None else 60.0
        days.append(
            {
                "date": times[i],
                "temp_max": float(t_max),
                "temp_min": float(t_min),
                "temp_avg": round((float(t_max) + float(t_min)) / 2.0, 1),
                "rain_mm": float(rain_mm),
                "humidity": float(hum),
            }
        )
    return days