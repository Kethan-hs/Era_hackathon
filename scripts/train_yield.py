import pandas as pd
import numpy as np
import os
import logging
import joblib
import json
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error, r2_score

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

FEATURES_DIR = "data/features"
MODELS_DIR = "models"
REPORTS_DIR = "reports"

def train():
    path = os.path.join(FEATURES_DIR, "yield_and_profit_features.csv")
    df = pd.read_csv(path)
    
    # Target and features
    target = 'yield'
    # We exclude 'production', 'crop_year' and financial columns
    features = ['crop', 'season', 'state', 'area', 'annual_rainfall', 'fertilizer', 'pesticide']
    
    X = df[features]
    y = df[target]
    
    categorical_features = ['crop', 'season', 'state']
    numeric_features = ['area', 'annual_rainfall', 'fertilizer', 'pesticide']
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ])
    
    pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(n_estimators=100, random_state=42))
    ])
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    logging.info("Training Yield Model (RandomForestRegressor Pipeline)...")
    pipeline.fit(X_train, y_train)
    
    y_pred = pipeline.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    logging.info(f"Model MSE: {mse:.4f}, R2: {r2:.4f}")
    
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)
    
    model_path = os.path.join(MODELS_DIR, "yield_model.joblib")
    joblib.dump(pipeline, model_path)
    logging.info(f"Saved yield pipeline to {model_path}")
    
    report = {"mse": mse, "r2": r2}
    report_path = os.path.join(REPORTS_DIR, "yield_report.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=4)

if __name__ == "__main__":
    train()
