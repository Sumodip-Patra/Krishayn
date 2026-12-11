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


def fetch_forecast(tehsil:str)->dict:
    lat, lon = NAGPUR_TEHSILS.get(tehsil,NAGPUR_TEHSILS["Nagpur"])

    url= "https://api.open-meteo.com/v1/forecast"
    params={
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "forecast_days": 14,
        "timezone": "Asia/Kolkata"
    }

    data = requests.get(url,params=params,timeout=10).json()
    daily = data["daily"]

    forecast_days= [
        {
            "date": daily["time"][i],
            "temp_max": daily["temperature_2m_max"][i],
            "temp_min": daily["temperature_2m_min"][i],
            "rain_mm": daily["precipitation_sum"][i]
        }
        for i in range(len(daily["time"]))
    ]

    return {
        "tehsil": tehsil,
        "current":{
            "temp": data["current"]["temperature_2m"],
            "humidity": data["current"]["relative_humidity_2m"]
        },
        "daily": forecast_days

    }
