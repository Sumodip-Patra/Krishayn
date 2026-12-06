# Nagpur Crop Recommendation & Weather Risk Engine

Machine learning engine for recommending crops suited to Nagpur district conditions and assessing weather risks (heat, excess rainfall, and drought) using historical and forecast weather data.

## Project Structure

```text
ml/
├── data/
│   ├── cache/
│   │   └── nagpur_history.json     # Monthly historical weather averages (Open-Meteo)
│   ├── Crop_recommendation.csv     # Training dataset
│   └── crop_metadata.json          # Season, sowing window, duration, and water needs
├── weather/
│   ├── config.py                   # Open-Meteo API & cache configuration
│   └── fetch.py                    # Weather forecast/cache helper
├── crop_model.pkl                  # Trained Random Forest classifier (9 Nagpur crops)
├── fetch_history.py                # Fetches 5-year Nagpur weather history from Open-Meteo
├── ml_engine.py                    # Crop recommendation & weather risk calculation engine
└── train_model.py                  # Trains and saves crop_model.pkl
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

## Usage

Run all commands from the repository root:

- **Fetch historical weather data** (optional — cached data is already included):
  ```bash
  python ml/fetch_history.py
  ```

- **Train the model** (optional — pre-trained `ml/crop_model.pkl` is already included):
  ```bash
  python ml/train_model.py
  ```

- **Run crop recommendations & risk checks**:
  ```bash
  python ml/ml_engine.py
  ```
