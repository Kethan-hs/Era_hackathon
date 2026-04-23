import pandas as pd
import numpy as np
import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

PROCESSED_DIR = "data/processed"
FEATURES_DIR = "data/features"

def build_yield_and_profit_features():
    path = os.path.join(PROCESSED_DIR, "crop_yield.csv")
    if not os.path.exists(path):
        logging.warning(f"{path} not found.")
        return
    
    df = pd.read_csv(path)
    
    # Base synthetic economics for some common crops (Market Price per unit, Cost of Cultivation per area)
    # Just generating random reasonable ranges for the hackathon
    np.random.seed(42)
    
    # Generate synthetic price and cost with more realistic bounds
    # Market price per unit of production (e.g. INR per Tonne)
    df['market_price'] = np.random.uniform(20000, 50000, size=len(df))  
    # Cost of cultivation per unit area (e.g. INR per Hectare)
    df['cost_of_production'] = np.random.uniform(10000, 30000, size=len(df)) 
    
    # Calculate total revenue and profit
    df['revenue'] = df['production'] * df['market_price']
    df['total_cost'] = df['area'] * df['cost_of_production']
    df['profit'] = df['revenue'] - df['total_cost']
    
    # Calculate Risk (binary or continuous). Let's do a simple continuous risk score:
    # High cost and high weather variance -> high risk. 
    # For simplicity, we'll assign risk class: 0 (Low), 1 (Medium), 2 (High) based on profit margin
    df['profit_margin'] = df['profit'] / (df['total_cost'] + 1)
    
    conditions = [
        (df['profit_margin'] > 0.5),
        (df['profit_margin'] > 0),
        (df['profit_margin'] <= 0)
    ]
    choices = [0, 1, 2] # Low, Medium, High
    df['risk_class'] = np.select(conditions, choices, default=1)
    
    out_path = os.path.join(FEATURES_DIR, "yield_and_profit_features.csv")
    df.to_csv(out_path, index=False)
    logging.info(f"Built yield and profit features: {out_path} ({df.shape})")

def build_recommendation_features():
    path = os.path.join(PROCESSED_DIR, "crop_recommendation.csv")
    if not os.path.exists(path):
        logging.warning(f"{path} not found.")
        return
    
    df = pd.read_csv(path)
    # The recommendation dataset is already well formatted for classification
    # We will just copy it to features for consistency
    out_path = os.path.join(FEATURES_DIR, "recommendation_features.csv")
    df.to_csv(out_path, index=False)
    logging.info(f"Built recommendation features: {out_path} ({df.shape})")

def main():
    os.makedirs(FEATURES_DIR, exist_ok=True)
    build_recommendation_features()
    build_yield_and_profit_features()
    logging.info("Feature building complete.")

if __name__ == "__main__":
    main()
