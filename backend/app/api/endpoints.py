from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

from app.services.ml_service import ml_service

router = APIRouter()

# ─── Request Schemas ─────────────────────────────────────────────────────────

class CropRequest(BaseModel):
    n:           float = Field(..., ge=0, le=300,  description="Nitrogen (kg/ha)")
    p:           float = Field(..., ge=0, le=150,  description="Phosphorus (kg/ha)")
    k:           float = Field(..., ge=0, le=210,  description="Potassium (kg/ha)")
    temperature: float = Field(..., ge=5.0, le=50.0)
    humidity:    float = Field(..., ge=0.0, le=100.0)
    ph:          float = Field(..., ge=4.0, le=9.0)
    rainfall:    float = Field(..., ge=0.0)

class YieldRequest(BaseModel):
    crop:             str
    season:           str
    state:            str
    area:             float = Field(..., gt=0, le=10_000, description="Area in hectares")
    annual_rainfall:  float = Field(..., ge=0.0)
    fertilizer:       float = Field(..., ge=0.0, description="Fertilizer per hectare (kg/ha)")
    pesticide:        float = Field(..., ge=0.0, description="Pesticide per hectare (kg/ha)")

# ─── Static Knowledge Maps ───────────────────────────────────────────────────

SEASONAL_CALENDAR: Dict[str, str] = {
    "rice":       "Sow: Jun–Jul  |  Harvest: Nov–Dec",
    "wheat":      "Sow: Oct–Nov  |  Harvest: Mar–Apr",
    "cotton":     "Sow: May–Jun  |  Harvest: Oct–Nov",
    "sugarcane":  "Sow: Jan–Mar  |  Harvest: Dec–Mar",
    "maize":      "Sow: Jun–Jul  |  Harvest: Sep–Oct",
    "jute":       "Sow: Mar–Apr  |  Harvest: Jul–Aug",
    "soyabean":   "Sow: Jun–Jul  |  Harvest: Oct–Nov",
    "groundnut":  "Sow: Jun–Jul  |  Harvest: Oct–Nov",
    "barley":     "Sow: Oct–Nov  |  Harvest: Mar–Apr",
    "coffee":     "Year-round; peak harvest: Oct–Feb",
}

# Tradeoff matrix: best yield crop vs best profit crop vs lowest risk crop
CROP_TRADEOFFS: Dict[str, Dict[str, str]] = {
    "rice":      {"yield": "high",   "profit": "medium", "risk": "low"},
    "wheat":     {"yield": "medium", "profit": "medium", "risk": "low"},
    "cotton":    {"yield": "medium", "profit": "high",   "risk": "medium"},
    "sugarcane": {"yield": "high",   "profit": "high",   "risk": "medium"},
    "maize":     {"yield": "medium", "profit": "medium", "risk": "low"},
    "coffee":    {"yield": "low",    "profit": "high",   "risk": "high"},
}

# ─── Explanation Engine ───────────────────────────────────────────────────────

def generate_explanation(crop: str, temp: float, rain: float, ph: float, n: float) -> str:
    crop_l = crop.lower()
    facts = []
    if "rice" in crop_l or "jute" in crop_l:
        facts.append(f"requires high water availability — your rainfall ({rain:.0f} mm) supports this")
    if "wheat" in crop_l or "barley" in crop_l:
        facts.append("performs best in cool, dry conditions matching your temperature profile")
    if "cotton" in crop_l:
        facts.append(f"is a high-value cash crop thriving at {temp:.0f}°C with moderate irrigation")
    if "sugarcane" in crop_l:
        facts.append("yields high biomass in warm, humid climates similar to your inputs")
    if n > 60:
        facts.append(f"benefits from your nitrogen-rich soil ({n:.0f} kg/ha)")
    if 6.0 <= ph <= 7.5:
        facts.append(f"grows optimally in your neutral soil pH ({ph:.1f})")
    if not facts:
        facts.append("matches your soil's NPK profile and local climate conditions")
    return f"{crop.capitalize()} is recommended because it {' and '.join(facts[:2])}."

# ─── Endpoints ────────────────────────────────────────────────────────────────

@router.get("/health")
def health_check():
    return {"status": "healthy", "models_loaded": ml_service.recommendation_model is not None}


@router.post("/predict/crop")
def predict_crop(req: CropRequest):
    res = ml_service.predict_crop(
        req.n, req.p, req.k, req.temperature,
        req.humidity, req.ph, req.rainfall
    )
    if res is None:
        raise HTTPException(status_code=503, detail="Recommendation model not loaded")

    top_crop    = res["top_crops"][0]["crop"]
    explanation = generate_explanation(top_crop, req.temperature, req.rainfall, req.ph, req.n)
    calendar    = SEASONAL_CALENDAR.get(top_crop.lower(), "Check local monsoon timing for sowing")
    tradeoff    = CROP_TRADEOFFS.get(top_crop.lower(), {"yield": "medium", "profit": "medium", "risk": "medium"})

    return {
        "top_crops":        res["top_crops"],
        "drivers":          res["drivers"],
        "explanation":      explanation,
        "seasonal_calendar": calendar,
        "tradeoff":         tradeoff,
    }


@router.post("/predict/yield")
def predict_yield(req: YieldRequest):
    res = ml_service.predict_yield(
        req.crop, req.season, req.state, req.area,
        req.annual_rainfall, req.fertilizer, req.pesticide
    )
    if res is None:
        raise HTTPException(status_code=503, detail="Yield model not loaded")
    return res   # {predicted_yield, yield_low, yield_high}


@router.post("/predict/profit_risk")
def predict_profit_risk(req: YieldRequest):
    res = ml_service.predict_profit_and_risk(
        req.crop, req.season, req.state, req.area,
        req.annual_rainfall, req.fertilizer, req.pesticide
    )
    if res is None:
        raise HTTPException(status_code=503, detail="Profit/risk model not loaded")
    return res  # {profit, profit_low, profit_high, profit_per_ha, risk_class, risk_label}


@router.get("/demo/preset")
def get_demo_presets():
    """Realistic demo data for a 5-hectare rice farm in Karnataka."""
    return {
        "crop_recommendation": {
            "n": 90, "p": 42, "k": 43,
            "temperature": 23.5, "humidity": 82.0,
            "ph": 6.5, "rainfall": 202.9
        },
        "yield_prediction": {
            "crop": "Rice", "season": "Kharif", "state": "Karnataka",
            "area": 5.0,
            "annual_rainfall": 1150.0,
            "fertilizer": 120.0,   # kg/ha
            "pesticide": 2.5       # kg/ha
        }
    }
