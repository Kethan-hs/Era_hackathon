import pandas as pd
import numpy as np
import os
import logging
import joblib
import json
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

FEATURES_DIR = "data/features"
MODELS_DIR = "models"
REPORTS_DIR = "reports"

def train():
    path = os.path.join(FEATURES_DIR, "recommendation_features.csv")
    df = pd.read_csv(path)
    
    X = df.drop(columns=['label'])
    y = df['label']
    
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    
    X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42)
    
    logging.info("Training Recommendation Model (RandomForestClassifier)...")
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    
    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    logging.info(f"Model Accuracy: {acc:.4f}")
    
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)
    
    model_path = os.path.join(MODELS_DIR, "recommendation_model.joblib")
    encoder_path = os.path.join(MODELS_DIR, "recommendation_encoder.joblib")
    
    joblib.dump(clf, model_path)
    joblib.dump(le, encoder_path)
    logging.info(f"Saved model to {model_path} and encoder to {encoder_path}")
    
    report = classification_report(y_test, y_pred, target_names=le.classes_, output_dict=True)
    report_path = os.path.join(REPORTS_DIR, "recommendation_report.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=4)
        
if __name__ == "__main__":
    train()
