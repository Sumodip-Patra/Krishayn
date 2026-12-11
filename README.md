# Krishayn — Nagpur Smart Agriculture DSS

Full-stack Decision Support System (DSS) for farmers in **Nagpur district**, combining a FastAPI backend, SQLite persistence, a Random Forest crop recommendation & weather risk ML engine, and a responsive web dashboard.

## Features

- **Farmer Registration & Login:** Register farm details (`name`, `tehsil`, `soil_type`, `water_availability`, `land_area_acres`) with duplicate-entry prevention (`409 Conflict` on duplicate name + tehsil), or log in as an existing farmer to view your profile.
- **Weather & Risk Dashboard:** Live 14-day weather forecast and current conditions per Nagpur tehsil (`Nagpur`, `Katol`, `Ramtek`, `Umred`, `Hingna`, `Savner`, `Kamptee`), 5-year historical monthly rainfall chart, and interactive **Temperature / Rainfall Scenario Simulation** sliders for heat, excess rain, and drought risk.
- **ML Crop Suitability:** Recommends the top 4 crops from 9 Nagpur-relevant crops (`cotton`, `rice`, `maize`, `pigeonpeas`, `chickpea`, `mungbean`, `blackgram`, `orange`, `watermelon`) using soil defaults, live + historical rainfall blending, and farm water-fit scoring.
- **Compare Crops:** Side-by-side comparison table and duration chart for 2–3 selected crops.

## Project Structure

```text
├── backend/
│   ├── __init__.py
│   ├── database.py                 # SQLite setup & farmer CRUD/login queries
│   ├── main.py                     # FastAPI app, API routes, & static frontend mount
│   └── weather.py                  # Open-Meteo 14-day forecast fetcher by Nagpur tehsil
├── frontend/
│   ├── app.js                      # Frontend logic & live API integration
│   ├── index.html                  # Dashboard UI (Profile, Weather & Risk, Crops, Compare)
│   └── style.css                   # Responsive styling
├── ml/
│   ├── __init__.py
│   ├── data/
│   │   ├── cache/
│   │   │   └── nagpur_history.json # Monthly historical weather averages (Open-Meteo)
│   │   ├── Crop_recommendation.csv # Training dataset
│   │   └── crop_metadata.json      # Season, sowing window, duration, and water needs
│   ├── crop_model.pkl              # Trained Random Forest classifier (9 Nagpur crops)
│   ├── fetch_history.py            # Fetches 5-year Nagpur weather history from Open-Meteo
│   ├── ml_engine.py                # Crop recommendation & weather risk calculation engine
│   └── train_model.py              # Trains and saves crop_model.pkl
├── tests/
│   └── test_project.py             # Unit & FastAPI/ML integration tests
├── .gitignore
├── README.md
└── requirements.txt
```

## Setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

Start the FastAPI server from the repository root:

```bash
uvicorn backend.main:app --reload
```

Then open `http://127.0.0.1:8000` in your browser.

### Optional ML Scripts

- **Refresh historical weather cache** (cached data is already included):
  ```bash
  python ml/fetch_history.py
  ```
- **Retrain the Random Forest model** (pre-trained `ml/crop_model.pkl` is already included):
  ```bash
  python ml/train_model.py
  ```
- **Run ML engine standalone smoke check:**
  ```bash
  python ml/ml_engine.py
  ```

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/farmer` | Register a new farmer profile (rejects duplicate name + tehsil with `409`) |
| `POST` | `/api/farmer/login` | Log in an existing farmer by `name` and `tehsil` |
| `GET` | `/api/farmer/{farmer_id}` | Fetch a saved farmer profile by ID |
| `GET` | `/api/weather/{tehsil}` | Live 14-day forecast, historical monthly rainfall, and risk levels |
| `GET` | `/api/suitability/{farmer_id}` | Top 4 ML crop recommendations for the farmer's profile and live weather |
| `GET` | `/api/compare?crops=...` | Metadata for comparing selected crops side by side |
| `POST` | `/api/risk-scenario` | Recalculate heat, excess rain, and drought risks for scenario offsets |

## Running Tests

```bash
python -m pytest -v
```
