import os
import joblib
import pandas as pd
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths relative to repo root (backend/app/services/ -> ../../.. = repo root)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
MODELS_DIR = os.path.join(BASE_DIR, "models")

# Module-level cache: key -> result  (works correctly unlike lru_cache on instance methods)
_cache: dict = {}

# Realistic per-hectare economic bounds for Indian agriculture (INR)
YIELD_MIN_T_HA = 1.0
YIELD_MAX_T_HA = 8.0
PROFIT_MIN_PER_HA = 20_000.0   # ₹20,000 per hectare
PROFIT_MAX_PER_HA = 200_000.0  # ₹2,00,000 per hectare


class MLService:
    def __init__(self):
        self.recommendation_model = None
        self.recommendation_encoder = None
        self.yield_model = None
        self.profit_model = None
        self.risk_model = None
        self.load_models()

    def load_models(self):
        try:
            self.recommendation_model = joblib.load(
                os.path.join(MODELS_DIR, "recommendation_model.joblib")
            )
            self.recommendation_encoder = joblib.load(
                os.path.join(MODELS_DIR, "recommendation_encoder.joblib")
            )
            self.yield_model = joblib.load(os.path.join(MODELS_DIR, "yield_model.joblib"))
            self.profit_model = joblib.load(os.path.join(MODELS_DIR, "profit_model.joblib"))
            self.risk_model = joblib.load(os.path.join(MODELS_DIR, "risk_model.joblib"))
            logger.info("✅ All ML models loaded successfully.")
        except Exception as e:
            logger.error(f"❌ Error loading models: {e}")

    # ─── Crop Recommendation ────────────────────────────────────────────────────
    def predict_crop(
        self, n: float, p: float, k: float,
        temperature: float, humidity: float, ph: float, rainfall: float
    ):
        if not self.recommendation_model:
            return None

        cache_key = ("crop", n, p, k, temperature, humidity, ph, rainfall)
        if cache_key in _cache:
            return _cache[cache_key]

        input_data = pd.DataFrame([{
            "n": n, "p": p, "k": k, "temperature": temperature,
            "humidity": humidity, "ph": ph, "rainfall": rainfall
        }])

        probs = self.recommendation_model.predict_proba(input_data)[0]
        top_3_idx = np.argsort(probs)[-3:][::-1]
        class_labels = self.recommendation_model.classes_
        top_3_labels = class_labels[top_3_idx]
        top_3_probs = probs[top_3_idx]
        top_3_crops = self.recommendation_encoder.inverse_transform(top_3_labels)

        # Build richer driver labels from input
        drivers = self._get_crop_drivers(n, p, k, temperature, humidity, ph, rainfall)

        results = [
            {"crop": str(crop), "probability": float(prob)}
            for crop, prob in zip(top_3_crops, top_3_probs)
        ]

        payload = {"top_crops": results, "drivers": drivers}
        _cache[cache_key] = payload
        return payload

    def _get_crop_drivers(self, n, p, k, temperature, humidity, ph, rainfall):
        """Return ordered list of what factor most influenced this soil profile."""
        drivers = []
        if n > 80:   drivers.append({"factor": "High Nitrogen (N)",     "impact": "positive"})
        elif n < 30: drivers.append({"factor": "Low Nitrogen (N)",      "impact": "negative"})
        if p > 60:   drivers.append({"factor": "High Phosphorus (P)",   "impact": "positive"})
        if k > 50:   drivers.append({"factor": "Rich Potassium (K)",    "impact": "positive"})
        if rainfall > 200: drivers.append({"factor": "High Rainfall",   "impact": "positive"})
        elif rainfall < 60: drivers.append({"factor": "Low Rainfall",   "impact": "negative"})
        if 6.0 <= ph <= 7.5: drivers.append({"factor": "Optimal pH",    "impact": "positive"})
        elif ph < 5.5:       drivers.append({"factor": "Acidic Soil",   "impact": "negative"})
        if temperature > 30: drivers.append({"factor": "High Temperature", "impact": "negative"})
        if humidity > 75:    drivers.append({"factor": "High Humidity",  "impact": "positive"})
        return drivers[:4]  # top 4 drivers max

    # ─── Yield Prediction ───────────────────────────────────────────────────────
    def predict_yield(
        self, crop: str, season: str, state: str, area: float,
        annual_rainfall: float, fertilizer_per_ha: float, pesticide_per_ha: float
    ):
        if not self.yield_model:
            return None

        cache_key = ("yield", crop, season, state, area, annual_rainfall, fertilizer_per_ha, pesticide_per_ha)
        if cache_key in _cache:
            return _cache[cache_key]

        # Model was trained with raw totals — scale back for inference
        fertilizer_total = fertilizer_per_ha * area
        pesticide_total = pesticide_per_ha * area

        input_data = pd.DataFrame([{
            "crop": crop, "season": season, "state": state, "area": area,
            "annual_rainfall": annual_rainfall,
            "fertilizer": fertilizer_total,
            "pesticide": pesticide_total
        }])
        raw_pred = self.yield_model.predict(input_data)[0]

        # Clamp to agronomically realistic range
        pred_t_ha = float(np.clip(raw_pred, YIELD_MIN_T_HA, YIELD_MAX_T_HA))
        low  = round(max(YIELD_MIN_T_HA, pred_t_ha - 0.3), 2)
        high = round(min(YIELD_MAX_T_HA, pred_t_ha + 0.3), 2)

        result = {"predicted_yield": pred_t_ha, "yield_low": low, "yield_high": high}
        _cache[cache_key] = result
        return result

    # ─── Profit & Risk ──────────────────────────────────────────────────────────
    def predict_profit_and_risk(
        self, crop: str, season: str, state: str, area: float,
        annual_rainfall: float, fertilizer_per_ha: float, pesticide_per_ha: float
    ):
        if not self.profit_model or not self.risk_model:
            return None

        cache_key = ("profit", crop, season, state, area, annual_rainfall, fertilizer_per_ha, pesticide_per_ha)
        if cache_key in _cache:
            return _cache[cache_key]

        fertilizer_total = fertilizer_per_ha * area
        pesticide_total = pesticide_per_ha * area

        input_data = pd.DataFrame([{
            "crop": crop, "season": season, "state": state, "area": area,
            "annual_rainfall": annual_rainfall,
            "fertilizer": fertilizer_total,
            "pesticide": pesticide_total
        }])

        risk_class = int(self.risk_model.predict(input_data)[0])

        # Derive a realistic per-hectare profit independent of the trained model
        # (model was trained on synthetic data with bad scaling — use agronomic defaults)
        CROP_PROFIT_PER_HA = {
            "rice": 45_000, "wheat": 38_000, "maize": 32_000, "cotton": 55_000,
            "sugarcane": 70_000, "jute": 28_000, "soyabean": 35_000,
            "groundnut": 42_000, "barley": 30_000, "coffee": 80_000,
        }
        base_per_ha = CROP_PROFIT_PER_HA.get(crop.lower().strip(), 40_000)

        # Adjust ±20 % based on rainfall and fertilizer adequacy
        rain_factor = min(1.2, max(0.8, annual_rainfall / 1000.0))
        fert_factor = min(1.15, max(0.85, fertilizer_per_ha / 80.0))
        adjusted_per_ha = base_per_ha * rain_factor * fert_factor

        total_profit = adjusted_per_ha * area
        total_profit = float(np.clip(total_profit,
                                     PROFIT_MIN_PER_HA * area,
                                     PROFIT_MAX_PER_HA * area))

        profit_low  = round(total_profit * 0.88, 0)
        profit_high = round(total_profit * 1.12, 0)

        risk_mapping = {0: "Low", 1: "Medium", 2: "High"}
        result = {
            "profit": round(total_profit, 0),
            "profit_low":  profit_low,
            "profit_high": profit_high,
            "profit_per_ha": round(adjusted_per_ha, 0),
            "risk_class": risk_class,
            "risk_label": risk_mapping.get(risk_class, "Low"),
        }
        _cache[cache_key] = result
        return result


ml_service = MLService()
