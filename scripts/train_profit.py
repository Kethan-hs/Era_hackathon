import pandas as pd
import numpy as np
import os
import logging
import joblib
import json
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error, r2_score, accuracy_score, classification_report

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

FEATURES_DIR = "data/features"
MODELS_DIR = "models"
REPORTS_DIR = "reports"

def train():
    path = os.path.join(FEATURES_DIR, "yield_and_profit_features.csv")
    df = pd.read_csv(path)
    
    features = ['crop', 'season', 'state', 'area', 'annual_rainfall', 'fertilizer', 'pesticide']
    
    X = df[features]
    y_profit = df['profit']
    y_risk = df['risk_class']
    
    categorical_features = ['crop', 'season', 'state']
    numeric_features = ['area', 'annual_rainfall', 'fertilizer', 'pesticide']
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ])
    
    # Train Profit Regressor
    profit_pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(n_estimators=100, random_state=42))
    ])
    
    X_train, X_test, y_train_profit, y_test_profit = train_test_split(X, y_profit, test_size=0.2, random_state=42)
    logging.info("Training Profit Model (RandomForestRegressor)...")
    profit_pipeline.fit(X_train, y_train_profit)
    y_pred_profit = profit_pipeline.predict(X_test)
    mse = mean_squared_error(y_test_profit, y_pred_profit)
    r2 = r2_score(y_test_profit, y_pred_profit)
    logging.info(f"Profit Model MSE: {mse:.4f}, R2: {r2:.4f}")
    
    # Train Risk Classifier
    risk_pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('classifier', RandomForestClassifier(n_estimators=100, random_state=42))
    ])
    
    X_train, X_test, y_train_risk, y_test_risk = train_test_split(X, y_risk, test_size=0.2, random_state=42)
    logging.info("Training Risk Model (RandomForestClassifier)...")
    risk_pipeline.fit(X_train, y_train_risk)
    y_pred_risk = risk_pipeline.predict(X_test)
    acc = accuracy_score(y_test_risk, y_pred_risk)
    logging.info(f"Risk Model Accuracy: {acc:.4f}")
    
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)
    
    profit_model_path = os.path.join(MODELS_DIR, "profit_model.joblib")
    risk_model_path = os.path.join(MODELS_DIR, "risk_model.joblib")
    
    joblib.dump(profit_pipeline, profit_model_path)
    joblib.dump(risk_pipeline, risk_model_path)
    logging.info("Saved profit and risk pipelines.")
    
    report = {
        "profit_r2": r2,
        "profit_mse": mse,
        "risk_accuracy": acc,
        "risk_report": classification_report(y_test_risk, y_pred_risk, output_dict=True)
    }
    report_path = os.path.join(REPORTS_DIR, "profit_risk_report.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=4)

if __name__ == "__main__":
    train()
