import json
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import requests

NAGPUR_TEHSILS = {
    "Nagpur":  (21.1458, 79.0882),
    "Katol":   (21.2722, 78.5861),
    "Ramtek":  (21.3958, 79.3267),
    "Umred":   (20.8540, 79.3247),
    "Hingna":  (21.0846, 78.9698),
    "Savner":  (21.3885, 78.9182),
    "Kamptee": (21.2233, 79.1904),
}

_CACHE: dict[str, tuple[float, dict]] = {}
_CACHE_TTL_SECONDS = 3600  # 1 hour
_HISTORY_PATH = Path(__file__).resolve().parent.parent / "ml" / "data" / "cache" / "nagpur_history.json"


def _historical_fallback(tehsil: str) -> dict:
    with open(_HISTORY_PATH, encoding="utf-8") as f:
        history = json.load(f)
    month_data = history[datetime.now().month - 1]
    t_max = month_data["avg_temp_max"]
    t_min = month_data["avg_temp_min"]
    daily_rain = round(month_data["avg_rainfall_mm"] / 30.0, 1)
    today = date.today()

    return {
        "tehsil": tehsil,
        "source": "historical_fallback",
        "current": {
            "temp": round((t_max + t_min) / 2.0, 1),
            "humidity": 65,
        },
        "daily": [
            {
                "date": (today + timedelta(days=i)).isoformat(),
                "temp_max": t_max,
                "temp_min": t_min,
                "rain_mm": daily_rain,
            }
            for i in range(14)
        ],
    }


def fetch_forecast(tehsil: str) -> dict:
    now = time.time()
    cached = _CACHE.get(tehsil)
    if cached and (now - cached[0]) < _CACHE_TTL_SECONDS:
        return cached[1]

    lat, lon = NAGPUR_TEHSILS.get(tehsil, NAGPUR_TEHSILS["Nagpur"])

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "forecast_days": 14,
        "timezone": "Asia/Kolkata"
    }

    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        daily = data["daily"]
        current = data["current"]
    except (requests.RequestException, ValueError, KeyError):
        if cached:
            return cached[1]
        return _historical_fallback(tehsil)

    forecast_days = [
        {
            "date": daily["time"][i],
            "temp_max": daily["temperature_2m_max"][i],
            "temp_min": daily["temperature_2m_min"][i],
            "rain_mm": daily["precipitation_sum"][i]
        }
        for i in range(len(daily["time"]))
    ]

    result = {
        "tehsil": tehsil,
        "source": "live",
        "current": {
            "temp": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"]
        },
        "daily": forecast_days
    }
    _CACHE[tehsil] = (now, result)
    return result
