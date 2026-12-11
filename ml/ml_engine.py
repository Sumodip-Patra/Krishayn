import joblib
import json
import pandas as pd
from datetime import datetime

with open("ml/data/cache/nagpur_history.json") as f:
    NAGPUR_HIST= json.load(f)

#Kaggle have the seasonal rainfall data while the nagpur_history.json has rainfall data upto 
# 14 days. therefore we are calculating the effective rainfall i.e 40% live and 60% historical

def estimated_seasonal_rainfall(forescat_rain:float, month: int=None)-> float:

    if month is None:
       month= datetime.now().month

    hist_rain =NAGPUR_HIST[month-1]["avg_rainfall_mm"]
    scaled_live_rain= forescat_rain*(30/14)

    return round((scaled_live_rain*0.4 +hist_rain*0.6),1)      

#loading the model
model = joblib.load("ml/crop_model.pkl")     

#opening crop metadata.json
with open("ml/data/crop_metadata.json") as f:
    CROP_META=json.load(f)

SOIL_DEFAULTS= {
    "Deep Black":    {"N": 50, "P": 40, "K": 45, "ph": 7.4},
    "Shallow Black": {"N": 35, "P": 30, "K": 35, "ph": 7.1},
    "Alluvial":      {"N": 70, "P": 45, "K": 45, "ph": 6.6},
}   


WATER_RANK={"Low":1, "Medium":2, "High":3}

def get_crop_recommendations(soil_type: str, water_availability: str, temperature: float, humidity: float, forecast_rain: float,month:int=None):
    soil = SOIL_DEFAULTS.get(soil_type, SOIL_DEFAULTS["Deep Black"])
    effective_rainfall= estimated_seasonal_rainfall(forecast_rain,month)
    row = pd.DataFrame([{
        "N": soil["N"],
        "P": soil["P"],
        "K": soil["K"],
        "temperature": temperature,
        "humidity": humidity,
        "ph": soil["ph"],
        "rainfall": effective_rainfall
    }])

    probs = model.predict_proba(row)[0]
    classes = model.classes_

    results = []
    farmer_water = WATER_RANK.get(water_availability, 2)

    for crop, prob in zip(classes, probs):
        meta = CROP_META[crop]
        crop_water = WATER_RANK[meta["water_need"]]

        # Penalize score slightly if farmer lacks required water
        score = float(prob)
        water_fit = "Good Fit" if farmer_water >= crop_water else "Water Deficit"
        if farmer_water < crop_water:
            score *= 0.6

        results.append({
            "crop": crop.capitalize(),
            "key": crop,
            "match_percent": round(score * 100, 1),
            "water_fit": water_fit,
            **meta
        })

    results.sort(key=lambda x: x["match_percent"], reverse=True)
    return results[:4]



def calculate_risks(forecast_days: list, temp_offset: float = 0.0, rain_multiplier: float = 1.0):
    """
    forecast_days: list of dicts like [{"temp_max": 38.2, "rain_mm": 4.5}, ...] (14 days)
    temp_offset: slider value in °C (e.g., -5 to +5)
    rain_multiplier: slider value (e.g., 0.5 for -50%, 1.5 for +50%)
    """
    adjusted_temps = [d["temp_max"] + temp_offset for d in forecast_days]
    adjusted_rains = [max(0.0, d["rain_mm"] * rain_multiplier) for d in forecast_days]

    hot_days = sum(1 for t in adjusted_temps if t >= 40.0)
    rain_7d = sum(adjusted_rains[:7])
    rain_14d = sum(adjusted_rains[:14])

    # 1. Heat Risk
    if hot_days >= 3:
        heat = {"level": "High", "reason": f"{hot_days} days expected above 40°C"}
    elif max(adjusted_temps) >= 36.0:
        heat = {"level": "Medium", "reason": f"Peak temperature reaching {round(max(adjusted_temps), 1)}°C"}
    else:
        heat = {"level": "Low", "reason": "Temperatures within safe crop range"}

    # 2. Excess Rainfall Risk
    if rain_7d >= 100:
        flood = {"level": "High", "reason": f"{round(rain_7d, 1)} mm rainfall expected in 7 days"}
    elif rain_7d >= 50:
        flood = {"level": "Medium", "reason": f"Moderate-heavy rain ({round(rain_7d, 1)} mm) in 7 days"}
    else:
        flood = {"level": "Low", "reason": "No heavy rainfall spike expected"}

    # 3. Drought / Dry Spell Risk
    if rain_14d < 10:
        drought = {"level": "High", "reason": f"Only {round(rain_14d, 1)} mm rain expected over 14 days"}
    elif rain_14d < 30:
        drought = {"level": "Medium", "reason": f"Low rainfall ({round(rain_14d, 1)} mm) over 14 days"}
    else:
        drought = {"level": "Low", "reason": "Adequate moisture expected over 14 days"}

    return {"heat_risk": heat, "excess_rain_risk": flood, "drought_risk": drought}




def get_sowing_verdict(forecast_days:list, water_availability:str= "Medium")->dict:
    rain_3d= sum(d["rain_mm"] for d in forecast_days[:3])
    rain_14d = sum(d["rain_mm"] for d in forecast_days[:14])
    hot_days= sum(1 for d in forecast_days[:7] if d["temp_max"] >=40.0)

    if hot_days>=3:
        return{
            "status": "AVOID",
            "en": f"Avoid sowing — {hot_days} extreme heat days (>40°C) expected this week.",
            "mr": f"पेरणी टाळा — या आठवड्यात {hot_days} दिवस तीव्र उष्णता (>40°C) राहील.",
        }
    
    if rain_14d < 5 and water_availability == "Low":
        return {
            "status": "AVOID",
            "en": "Avoid sowing — dry spell (<5 mm rain in 14 days) with low water availability.",
            "mr": "पेरणी टाळा — पुढील १४ दिवस पाऊस नाही आणि पाण्याची उपलब्धता कमी आहे.",
        }
    if rain_3d >= 40:
        return {
            "status": "WAIT",
            "en": f"Wait 3–4 days — heavy rain ({round(rain_3d, 1)} mm) in next 72 hours risks seed washout.",
            "mr": f"३–४ दिवस थांबा — पुढील ७२ तासांत जोरदार पाऊस ({round(rain_3d, 1)} मिमी) बियाणे वाहून नेऊ शकतो.",
        }
    return {
        "status": "SOW_NOW",
        "en": "Stable weather window — no immediate storm or heatwave expected.",
        "mr": "हवामान स्थिर आहे — पुढील काही दिवसांत वादळ किंवा उष्णतेची लाट अपेक्षित नाही.",
    }