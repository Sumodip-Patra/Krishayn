from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.database import create_farmer, get_farmer, init_db
from backend.weather import (
    build_forecast_days,
    fetch_14day_forecast,
    get_tehsil_coords,
    load_crop_metadata,
    load_nagpur_history,
)
from ml.ml_engine import calculate_risks, get_crop_recommendations

app = FastAPI(title="Nagpur Smart Agriculture Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class FarmerCreate(BaseModel):
    name: str
    tehsil: str
    soil_type: str
    water_availability: str
    land_area_acres: float


class RiskScenarioRequest(BaseModel):
    tehsil: str
    temp_change: float = 0.0
    rain_change: float = 0.0


@app.on_event("startup")
def on_startup():
    init_db()


@app.post("/farmer")
def register_farmer(payload: FarmerCreate):
    coords = get_tehsil_coords(payload.tehsil)
    if not coords:
        raise HTTPException(status_code=400, detail=f"Unknown tehsil: {payload.tehsil}")

    record = create_farmer(
        {
            "name": payload.name.strip(),
            "tehsil": coords["tehsil"],
            "lat": coords["lat"],
            "lon": coords["lon"],
            "soil_type": payload.soil_type.strip(),
            "water_availability": payload.water_availability.strip(),
            "land_area_acres": payload.land_area_acres,
        }
    )
    return record


@app.get("/farmer/{farmer_id}")
def read_farmer(farmer_id: int):
    farmer = get_farmer(farmer_id)
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer not found")
    return farmer


@app.get("/weather/{tehsil}")
def get_weather(tehsil: str):
    coords = get_tehsil_coords(tehsil)
    if not coords:
        raise HTTPException(status_code=400, detail=f"Unknown tehsil: {tehsil}")

    raw = fetch_14day_forecast(coords["lat"], coords["lon"])
    days = build_forecast_days(raw)
    history = load_nagpur_history()

    current_temp = days[0]["temp_avg"] if days else None
    rain_7d = round(sum(d["rain_mm"] for d in days[:7]), 1)
    avg_humidity = round(sum(d["humidity"] for d in days) / len(days), 1) if days else None

    return {
        "tehsil": coords["tehsil"],
        "lat": coords["lat"],
        "lon": coords["lon"],
        "summary": {
            "current_temp": current_temp,
            "rain_7d": rain_7d,
            "humidity": avg_humidity,
        },
        "forecast_14d": days,
        "historical_monthly": history,
    }


@app.get("/suitability/{farmer_id}")
def get_suitability(farmer_id: int):
    farmer = get_farmer(farmer_id)
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer not found")

    raw = fetch_14day_forecast(farmer["lat"], farmer["lon"])
    days = build_forecast_days(raw)
    avg_temp = round(sum(d["temp_avg"] for d in days) / len(days), 1) if days else 28.5
    avg_humidity = round(sum(d["humidity"] for d in days) / len(days), 1) if days else 72.0
    total_rain = round(sum(d["rain_mm"] for d in days), 1) if days else 120.0

    recommendations = get_crop_recommendations(
        farmer["soil_type"],
        farmer["water_availability"],
        avg_temp,
        avg_humidity,
        total_rain,
    )
    return {
        "farmer": farmer,
        "weather_inputs": {
            "temp": avg_temp,
            "humidity": avg_humidity,
            "rain": total_rain,
        },
        "recommendations": recommendations,
    }


@app.get("/compare")
def compare_crops(crops: str = Query(..., description="Comma-separated crop names")):
    requested = [c.strip().lower() for c in crops.split(",") if c.strip()]
    if not requested:
        raise HTTPException(status_code=400, detail="Provide at least one crop name")

    metadata = load_crop_metadata()
    matched = []
    if isinstance(metadata, dict):
        for crop_name, info in metadata.items():
            if crop_name.lower() in requested:
                matched.append({"crop": crop_name, **(info if isinstance(info, dict) else {"details": info})})
    elif isinstance(metadata, list):
        for item in metadata:
            name = str(item.get("crop_name") or item.get("crop") or "")
            if name.lower() in requested:
                matched.append(item)

    return {"crops": matched}


@app.post("/risk-scenario")
def simulate_risk_scenario(payload: RiskScenarioRequest):
    coords = get_tehsil_coords(payload.tehsil)
    if not coords:
        raise HTTPException(status_code=400, detail=f"Unknown tehsil: {payload.tehsil}")

    raw = fetch_14day_forecast(coords["lat"], coords["lon"])
    days = build_forecast_days(raw)
    rain_multiplier = max(0.0, 1.0 + (payload.rain_change / 100.0))

    risks = calculate_risks(
        days,
        temp_offset=payload.temp_change,
        rain_multiplier=rain_multiplier,
    )
    return {
        "tehsil": coords["tehsil"],
        "temp_change": payload.temp_change,
        "rain_change": payload.rain_change,
        "risks": risks,
    }