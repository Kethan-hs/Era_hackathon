import sys
import os
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))

from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_demo_presets():
    response = client.get("/api/demo/preset")
    assert response.status_code == 200
    assert "crop_recommendation" in response.json()
    assert "yield_prediction" in response.json()

def test_predict_crop():
    payload = {
        "n": 90, "p": 42, "k": 43, 
        "temperature": 20.8, "humidity": 82.0, 
        "ph": 6.5, "rainfall": 202.9
    }
    response = client.post("/api/predict/crop", json=payload)
    # Could be 503 if models aren't trained, but assuming they are:
    if response.status_code == 200:
        assert "recommended_crop" in response.json()
    else:
        assert response.status_code == 503

def test_predict_yield():
    payload = {
        "crop": "Rice", "season": "Kharif     ", "state": "Assam",
        "area": 100000.0, "annual_rainfall": 2051.4,
        "fertilizer": 7000000.0, "pesticide": 20000.0
    }
    response = client.post("/api/predict/yield", json=payload)
    if response.status_code == 200:
        assert "predicted_yield" in response.json()
    else:
        assert response.status_code == 503

def test_predict_profit_risk():
    payload = {
        "crop": "Rice", "season": "Kharif     ", "state": "Assam",
        "area": 100000.0, "annual_rainfall": 2051.4,
        "fertilizer": 7000000.0, "pesticide": 20000.0
    }
    response = client.post("/api/predict/profit_risk", json=payload)
    if response.status_code == 200:
        assert "profit" in response.json()
        assert "risk_class" in response.json()
        assert "risk_label" in response.json()
    else:
        assert response.status_code == 503
