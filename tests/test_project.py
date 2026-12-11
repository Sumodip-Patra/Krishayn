import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import joblib
import pandas as pd
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ml import ml_engine

EXPECTED_CROPS = {
    "cotton",
    "rice",
    "maize",
    "pigeonpeas",
    "chickpea",
    "mungbean",
    "blackgram",
    "orange",
    "watermelon",
}


class TestProjectDataAndModel(unittest.TestCase):
    def test_dataset_columns_and_crops(self):
        csv_path = ROOT_DIR / "ml" / "data" / "Crop_recommendation.csv"
        self.assertTrue(csv_path.exists(), "Missing Crop_recommendation.csv")
        df = pd.read_csv(csv_path)
        expected_cols = {"N", "P", "K", "temperature", "humidity", "ph", "rainfall", "label"}
        self.assertTrue(expected_cols.issubset(df.columns))
        self.assertTrue(EXPECTED_CROPS.issubset(set(df["label"].unique())))

    def test_crop_metadata_complete(self):
        meta_path = ROOT_DIR / "ml" / "data" / "crop_metadata.json"
        self.assertTrue(meta_path.exists(), "Missing crop_metadata.json")
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)

        self.assertEqual(set(meta.keys()), EXPECTED_CROPS)
        for crop, info in meta.items():
            for key in ("season", "sowing_window", "duration_days", "water_need"):
                self.assertIn(key, info, f"Missing '{key}' for crop '{crop}'")
            self.assertIn(info["water_need"].lower(), {"low", "medium", "high"})

    def test_nagpur_history_cache(self):
        hist_path = ROOT_DIR / "ml" / "data" / "cache" / "nagpur_history.json"
        self.assertTrue(hist_path.exists(), "Missing nagpur_history.json")
        with open(hist_path, encoding="utf-8") as f:
            history = json.load(f)

        self.assertEqual(len(history), 12)
        for entry in history:
            for key in ("month", "avg_temp_max", "avg_temp_min", "avg_rainfall_mm"):
                self.assertIn(key, entry)

    def test_trained_model_loads_and_has_expected_classes(self):
        model_path = ROOT_DIR / "ml" / "crop_model.pkl"
        self.assertTrue(model_path.exists(), "Missing crop_model.pkl")
        model = joblib.load(model_path)
        self.assertTrue(hasattr(model, "predict_proba"))
        self.assertEqual(set(model.classes_), EXPECTED_CROPS)


class TestMLEngine(unittest.TestCase):
    def test_estimated_seasonal_rainfall(self):
        month = 7
        forecast_rain = 140.0
        hist_rain = ml_engine.NAGPUR_HIST[month - 1]["avg_rainfall_mm"]
        expected = round((forecast_rain * (30 / 14) * 0.4 + hist_rain * 0.6), 1)
        self.assertEqual(ml_engine.estimated_seasonal_rainfall(forecast_rain, month=month), expected)
        self.assertIsInstance(ml_engine.estimated_seasonal_rainfall(50.0), float)

    def test_get_crop_recommendations_structure_and_sorting(self):
        recs = ml_engine.get_crop_recommendations("Deep Black", "Medium", 28.5, 72.0, 120.0, month=7)
        self.assertEqual(len(recs), 4)
        scores = [r["match_percent"] for r in recs]
        self.assertEqual(scores, sorted(scores, reverse=True))
        for rec in recs:
            for key in ("crop", "key", "match_percent", "water_fit", "season", "sowing_window", "duration_days", "water_need"):
                self.assertIn(key, rec)

    def test_water_availability_deficit_and_good_fit(self):
        recs = ml_engine.get_crop_recommendations("Alluvial", "Low", 28.5, 72.0, 120.0, month=7)
        for rec in recs:
            expected_fit = "Good Fit" if rec["water_need"].lower() == "low" else "Water Deficit"
            self.assertEqual(rec["water_fit"], expected_fit)

    def test_unknown_soil_falls_back_to_deep_black(self):
        default_recs = ml_engine.get_crop_recommendations("Deep Black", "Medium", 28.5, 72.0, 120.0, month=7)
        unknown_recs = ml_engine.get_crop_recommendations("Unknown Soil", "Medium", 28.5, 72.0, 120.0, month=7)
        self.assertEqual(default_recs, unknown_recs)


class TestRiskCalculation(unittest.TestCase):
    def test_high_heat_and_high_drought(self):
        forecast = [{"temp_max": 39.0, "rain_mm": 1.0}] * 14
        risks = ml_engine.calculate_risks(forecast, temp_offset=2.0, rain_multiplier=0.5)
        self.assertEqual(risks["heat_risk"]["level"], "High")
        self.assertEqual(risks["excess_rain_risk"]["level"], "Low")
        self.assertEqual(risks["drought_risk"]["level"], "High")

    def test_medium_heat_and_high_excess_rain(self):
        forecast = [{"temp_max": 37.0, "rain_mm": 20.0}] * 14
        risks = ml_engine.calculate_risks(forecast, temp_offset=0.0, rain_multiplier=1.0)
        self.assertEqual(risks["heat_risk"]["level"], "Medium")
        self.assertEqual(risks["excess_rain_risk"]["level"], "High")
        self.assertEqual(risks["drought_risk"]["level"], "Low")

    def test_safe_conditions_and_negative_rain_multiplier_clamped(self):
        forecast = [{"temp_max": 30.0, "rain_mm": 5.0}] * 14
        risks = ml_engine.calculate_risks(forecast, temp_offset=0.0, rain_multiplier=-1.0)
        self.assertEqual(risks["heat_risk"]["level"], "Low")
        self.assertEqual(risks["excess_rain_risk"]["level"], "Low")
        self.assertEqual(risks["drought_risk"]["level"], "High")
        self.assertIn("0.0 mm", risks["drought_risk"]["reason"])


class TestBackendAndMLIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from backend import database, main

        cls.tmp_dir = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.orig_db_path = database.DB_PATH
        database.DB_PATH = str(Path(cls.tmp_dir.name) / "test_agri.db")
        database.init_db()
        cls.client = TestClient(main.app)

    @classmethod
    def tearDownClass(cls):
        from backend import database

        database.DB_PATH = cls.orig_db_path
        cls.tmp_dir.cleanup()

    @staticmethod
    def _mock_forecast(tehsil="Nagpur"):
        return {
            "tehsil": tehsil,
            "current": {"temp": 29.0, "humidity": 72.0},
            "daily": [
                {"date": f"2026-07-{i + 1:02d}", "temp_max": 34.0, "temp_min": 24.0, "rain_mm": 8.0}
                for i in range(14)
            ],
        }

    def test_farmer_crud_and_suitability_communicates_with_ml(self):
        create_res = self.client.post(
            "/api/farmer",
            json={
                "name": "Ramesh",
                "tehsil": "Katol",
                "soil_type": "Deep Black",
                "water_availability": "Medium",
                "land_area_acres": 4.5,
            },
        )
        self.assertEqual(create_res.status_code, 200)
        farmer = create_res.json()
        self.assertIn("id", farmer)

        get_res = self.client.get(f"/api/farmer/{farmer['id']}")
        self.assertEqual(get_res.status_code, 200)
        self.assertEqual(get_res.json()["name"], "Ramesh")

        with patch("backend.main.fetch_forecast", side_effect=self._mock_forecast):
            suit_res = self.client.get(f"/api/suitability/{farmer['id']}?month=7")
        self.assertEqual(suit_res.status_code, 200)
        body = suit_res.json()
        self.assertEqual(body["farmer"]["id"], farmer["id"])
        self.assertEqual(len(body["recommendations"]), 4)
        self.assertIn("match_percent", body["recommendations"][0])
        self.assertIn("water_fit", body["recommendations"][0])

    def test_weather_and_risk_scenario_endpoints(self):
        with patch("backend.main.fetch_forecast", side_effect=self._mock_forecast):
            weather_res = self.client.get("/api/weather/Nagpur")
            risk_res = self.client.post(
                "/api/risk-scenario",
                json={"tehsil": "Nagpur", "temp_offset": 7.0, "rain_multiplier": 0.0},
            )

        self.assertEqual(weather_res.status_code, 200)
        w_body = weather_res.json()
        self.assertEqual(w_body["tehsil"], "Nagpur")
        self.assertEqual(len(w_body["historical_monthly"]), 12)
        self.assertEqual(len(w_body["daily_forecast"]), 14)
        self.assertIn("heat_risk", w_body["risks"])

        self.assertEqual(risk_res.status_code, 200)
        r_body = risk_res.json()
        self.assertEqual(r_body["risks"]["heat_risk"]["level"], "High")
        self.assertEqual(r_body["risks"]["drought_risk"]["level"], "High")

    def test_compare_crops_and_invalid_inputs(self):
        cmp_res = self.client.get("/api/compare?crops=cotton,chickpea")
        self.assertEqual(cmp_res.status_code, 200)
        cmp_body = cmp_res.json()
        self.assertEqual([c["key"] for c in cmp_body["crops"]], ["cotton", "chickpea"])
        self.assertEqual(set(cmp_body["all_available"]), EXPECTED_CROPS)

        bad_farmer = self.client.post(
            "/api/farmer",
            json={
                "name": "Test",
                "tehsil": "UnknownTehsil",
                "soil_type": "Deep Black",
                "water_availability": "Medium",
                "land_area_acres": 2.0,
            },
        )
        self.assertEqual(bad_farmer.status_code, 400)
        self.assertEqual(self.client.get("/api/farmer/999999").status_code, 404)

    def test_duplicate_farmer_not_allowed(self):
        payload = {
            "name": "Suresh",
            "tehsil": "Ramtek",
            "soil_type": "Alluvial",
            "water_availability": "High",
            "land_area_acres": 3.0,
        }
        first = self.client.post("/api/farmer", json=payload)
        self.assertEqual(first.status_code, 200)

        dup = self.client.post("/api/farmer", json={**payload, "name": "suresh"})
        self.assertEqual(dup.status_code, 409)

        login_ok = self.client.post("/api/farmer/login", json={"name": " suresh ", "tehsil": "Ramtek"})
        self.assertEqual(login_ok.status_code, 200)
        self.assertEqual(login_ok.json()["id"], first.json()["id"])

        login_missing = self.client.post("/api/farmer/login", json={"name": "Unknown", "tehsil": "Ramtek"})
        self.assertEqual(login_missing.status_code, 404)

        login_bad_tehsil = self.client.post("/api/farmer/login", json={"name": "Suresh", "tehsil": "Invalid"})
        self.assertEqual(login_bad_tehsil.status_code, 400)

    def test_frontend_served_by_backend(self):
        index_res = self.client.get("/")
        self.assertEqual(index_res.status_code, 200)
        self.assertIn("Smart Agriculture", index_res.text)
        self.assertIn('id="profile-view"', index_res.text)
        self.assertIn('id="login-form"', index_res.text)
        self.assertNotIn("Live Open-Meteo", index_res.text)

        js_res = self.client.get("/app.js")
        self.assertEqual(js_res.status_code, 200)
        self.assertIn("/api/suitability/", js_res.text)
        self.assertIn("renderProfileView", js_res.text)

    def test_weather_429_falls_back_to_historical_data(self):
        import requests
        from backend import weather

        weather._CACHE.clear()
        with patch("backend.weather.requests.get", side_effect=requests.HTTPError("429 Too Many Requests")):
            result = weather.fetch_forecast("Nagpur")

        self.assertEqual(result["tehsil"], "Nagpur")
        self.assertEqual(result["source"], "historical_fallback")
        self.assertEqual(len(result["daily"]), 14)
        self.assertIn("temp", result["current"])
        self.assertIn("humidity", result["current"])


if __name__ == "__main__":
    unittest.main()
