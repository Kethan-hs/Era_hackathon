import os
import shutil
import subprocess
import urllib.request
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

RAW_DATA_DIR = Path("data/raw")
TEMP_DIR = Path("data/temp")

# Repositories to try
REPOSITORIES = [
    {
        "url": "https://github.com/AbhishekKandoi/Crop-Yield-Prediction-based-on-Indian-Agriculture",
        "name": "crop_yield_indian_agri"
    },
    {
        "url": "https://github.com/Aswins10/Agricultural-Crop-Yield-in-Indian-States-Dataset",
        "name": "agri_crop_yield_states"
    }
]

def run_command(command, cwd=None):
    try:
        result = subprocess.run(command, cwd=cwd, check=True, capture_output=True, text=True)
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Command failed: {' '.join(command)}")
        logger.error(e.stderr)
        return False

def clone_repo(url, dest_dir):
    logger.info(f"Attempting to clone {url} to {dest_dir}")
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    success = run_command(["git", "clone", "--depth", "1", url, str(dest_dir)])
    return success

def extract_csvs(src_dir, dest_dir):
    csv_files = list(src_dir.rglob("*.csv"))
    extracted = 0
    for csv_file in csv_files:
        # Avoid copying already copied files if nested
        dest_path = dest_dir / csv_file.name
        # Simple conflict resolution: if exists, append prefix
        if dest_path.exists():
            dest_path = dest_dir / f"{src_dir.name}_{csv_file.name}"
        shutil.copy2(csv_file, dest_path)
        logger.info(f"Copied {csv_file.name} to {dest_path}")
        extracted += 1
    return extracted

def generate_fallback_data():
    logger.warning("Generating fallback synthetic dataset...")
    import pandas as pd
    import numpy as np

    # Synthetic Yield Data
    np.random.seed(42)
    n_samples = 1000
    crops = ["Rice", "Wheat", "Maize", "Cotton", "Sugarcane"]
    states = ["Maharashtra", "Punjab", "Uttar Pradesh", "Andhra Pradesh", "Gujarat"]
    seasons = ["Kharif", "Rabi", "Whole Year"]

    yield_data = pd.DataFrame({
        "Crop": np.random.choice(crops, n_samples),
        "State": np.random.choice(states, n_samples),
        "Season": np.random.choice(seasons, n_samples),
        "Area": np.random.uniform(10, 1000, n_samples),
        "Rainfall": np.random.uniform(50, 300, n_samples),
        "Temperature": np.random.uniform(20, 40, n_samples),
        "Production": 0 # to be calculated
    })
    
    # Calculate synthetic production based on area and random yield
    base_yield = np.random.uniform(1, 5, n_samples)
    yield_data["Production"] = yield_data["Area"] * base_yield
    yield_data.to_csv(RAW_DATA_DIR / "fallback_yield.csv", index=False)
    
    # Synthetic Recommendation Data
    recommendation_data = pd.DataFrame({
        "N": np.random.uniform(0, 140, n_samples),
        "P": np.random.uniform(5, 145, n_samples),
        "K": np.random.uniform(5, 205, n_samples),
        "temperature": np.random.uniform(8, 45, n_samples),
        "humidity": np.random.uniform(14, 100, n_samples),
        "ph": np.random.uniform(3.5, 10, n_samples),
        "rainfall": np.random.uniform(20, 300, n_samples),
        "label": np.random.choice(crops, n_samples)
    })
    recommendation_data.to_csv(RAW_DATA_DIR / "fallback_recommendation.csv", index=False)
    logger.info("Fallback datasets generated successfully.")


def main():
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    
    total_csvs = 0
    
    for repo in REPOSITORIES:
        repo_dir = TEMP_DIR / repo["name"]
        if clone_repo(repo["url"], repo_dir):
            extracted = extract_csvs(repo_dir, RAW_DATA_DIR)
            total_csvs += extracted
        else:
            logger.warning(f"Failed to fetch from {repo['url']}")
            
    # Cleanup temp dir
    if TEMP_DIR.exists():
        try:
            shutil.rmtree(TEMP_DIR)
        except Exception as e:
            logger.warning(f"Failed to remove temp directory: {e}")

    if total_csvs == 0:
        logger.error("No CSV files could be retrieved from any source.")
        generate_fallback_data()
    else:
        logger.info(f"Successfully retrieved {total_csvs} CSV files.")

if __name__ == "__main__":
    main()
