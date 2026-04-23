import os
import joblib

MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../models'))

def test_models_exist():
    assert os.path.exists(os.path.join(MODELS_DIR, "recommendation_model.joblib"))
    assert os.path.exists(os.path.join(MODELS_DIR, "recommendation_encoder.joblib"))
    assert os.path.exists(os.path.join(MODELS_DIR, "yield_model.joblib"))
    assert os.path.exists(os.path.join(MODELS_DIR, "profit_model.joblib"))
    assert os.path.exists(os.path.join(MODELS_DIR, "risk_model.joblib"))

def test_model_loading():
    model = joblib.load(os.path.join(MODELS_DIR, "recommendation_model.joblib"))
    assert model is not None
