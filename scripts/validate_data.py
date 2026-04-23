import pandas as pd
import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"

def clean_column_names(df):
    """Standardize column names to lowercase and underscores."""
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('/', '_')
    return df

def validate_and_clean_recommendation():
    path = os.path.join(RAW_DIR, "Crop Recommendation dataset.csv")
    if not os.path.exists(path):
        logging.warning(f"{path} not found.")
        return
    
    df = pd.read_csv(path)
    logging.info(f"Loaded Recommendation dataset: {df.shape}")
    
    df = clean_column_names(df)
    
    # Drop missing values
    df.dropna(inplace=True)
    
    # Remove duplicates
    df.drop_duplicates(inplace=True)
    
    out_path = os.path.join(PROCESSED_DIR, "crop_recommendation.csv")
    df.to_csv(out_path, index=False)
    logging.info(f"Saved cleaned Recommendation dataset to {out_path} ({df.shape})")

def validate_and_clean_yield_alternative():
    path = os.path.join(RAW_DIR, "crop_yield.csv")
    if not os.path.exists(path):
        logging.warning(f"{path} not found.")
        return
    
    df = pd.read_csv(path)
    logging.info(f"Loaded Yield Alternative dataset: {df.shape}")
    
    df = clean_column_names(df)
    
    # Drop missing values
    df.dropna(inplace=True)
    
    # Remove duplicates
    df.drop_duplicates(inplace=True)
    
    # Clean string columns
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].str.strip()
        
    out_path = os.path.join(PROCESSED_DIR, "crop_yield.csv")
    df.to_csv(out_path, index=False)
    logging.info(f"Saved cleaned Yield Alternative dataset to {out_path} ({df.shape})")

def main():
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    validate_and_clean_recommendation()
    validate_and_clean_yield_alternative()
    logging.info("Data validation and cleaning complete.")

if __name__ == "__main__":
    main()
