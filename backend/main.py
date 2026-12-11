from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.database import init_db, create_farmer, get_farmer, get_farmer_by_name_tehsil
from backend.weather import fetch_forecast, NAGPUR_TEHSILS
from ml.ml_engine import (
    get_crop_recommendations,
    calculate_risks,
    get_sowing_verdict,
    CROP_META,
    NAGPUR_HIST as NAGPUR_HISTORY
)

app = FastAPI(title="Nagpur Smart Agriculture DSS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


# --- Request Schemas ---
class FarmerCreate(BaseModel):
    name: str
    tehsil: str
    soil_type: str          # "Deep Black", "Shallow Black", "Alluvial"
    water_availability: str # "Low", "Medium", "High"
    land_area_acres: float


class FarmerLogin(BaseModel):
    name: str
    tehsil: str


class RiskScenarioRequest(BaseModel):
    tehsil: str
    temp_offset: float = 0.0      # e.g., -5.0 to +5.0 °C
    rain_multiplier: float = 1.0  # e.g., 0.5 (-50%) to 1.5 (+50%)


@app.post("/")
def about():
    return "Welcome to Krishayn"

# --- 1. Farmer Profile (Objective 1) ---
@app.post("/api/farmer")
def register_farmer(farmer: FarmerCreate):
    if farmer.tehsil not in NAGPUR_TEHSILS:
        raise HTTPException(status_code=400, detail="Invalid Nagpur tehsil")
    try:
        farmer_id = create_farmer(
            farmer.name, farmer.tehsil, farmer.soil_type,
            farmer.water_availability, farmer.land_area_acres
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"id": farmer_id, **farmer.model_dump()}


@app.post("/api/farmer/login")
def login_farmer(creds: FarmerLogin):
    if creds.tehsil not in NAGPUR_TEHSILS:
        raise HTTPException(status_code=400, detail="Invalid Nagpur tehsil")
    farmer = get_farmer_by_name_tehsil(creds.name, creds.tehsil)
    if not farmer:
        raise HTTPException(status_code=404, detail="No registered farmer found with this name and tehsil")
    return farmer


@app.get("/api/farmer/{farmer_id}")
def read_farmer(farmer_id: int):
    farmer = get_farmer(farmer_id)
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer not found")
    return farmer


def _safe_forecast(tehsil: str) -> dict:
    try:
        return fetch_forecast(tehsil)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


# --- 2. Weather Dashboard (Objective 3) ---
@app.get("/api/weather/{tehsil}")
def get_weather(tehsil: str):
    forecast = _safe_forecast(tehsil)
    risks = calculate_risks(forecast["daily"])
    return {
        "tehsil": forecast["tehsil"],
        "current": forecast["current"],
        "daily_forecast": forecast["daily"],
        "historical_monthly": NAGPUR_HISTORY,
        "risks": risks
    }


# --- 3. Crop Suitability (Objective 2) ---
@app.get("/api/suitability/{farmer_id}")
def crop_suitability(farmer_id: int, month: int | None = None):
    farmer = get_farmer(farmer_id)
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer not found")

    forecast = _safe_forecast(farmer["tehsil"])
    rain_14d = sum(day["rain_mm"] for day in forecast["daily"])

    recs = get_crop_recommendations(
        soil_type=farmer["soil_type"],
        water_availability=farmer["water_availability"],
        temperature=forecast["current"]["temp"],
        humidity=forecast["current"]["humidity"],
        forecast_rain=rain_14d,
        month=month
    )
    verdict = get_sowing_verdict(forecast["daily"], farmer["water_availability"])
    return {"farmer": farmer,"verdict":verdict, "recommendations": recs}


# --- 4. Crop Comparison (Objective 4) ---
@app.get("/api/compare")
def compare_crops(crops: str = Query(..., description="Comma-separated crop keys, e.g. cotton,chickpea")):
    keys = [c.strip().lower() for c in crops.split(",") if c.strip()]
    comparison = [
        {"key": k, "crop": k.capitalize(), **CROP_META[k]}
        for k in keys if k in CROP_META
    ]
    return {"crops": comparison, "all_available": list(CROP_META.keys())}


# --- 5. Weather Risk Scenarios (Objective 5) ---
@app.post("/api/risk-scenario")
def simulate_risk(req: RiskScenarioRequest):
    forecast = _safe_forecast(req.tehsil)
    risks = calculate_risks(
        forecast["daily"],
        temp_offset=req.temp_offset,
        rain_multiplier=req.rain_multiplier
    )
    return {"tehsil": req.tehsil, "risks": risks}


  


# --- Serve Frontend (Must stay at the very bottom) ---
if Path("frontend").is_dir():
    app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
