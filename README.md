# AgriSmart AI

A fully autonomous agricultural decision support system designed to optimize farming using Machine Learning.

## Features
- **Crop Recommendation**: Recommends the optimal crop based on N, P, K levels, temperature, humidity, pH, and rainfall using a RandomForest Classifier.
- **Yield Prediction**: Predicts crop yield (tonnes/hectare) based on crop type, area, rainfall, and inputs (fertilizer, pesticide) using a RandomForest Regressor Pipeline.
- **Profit & Risk Estimation**: Calculates projected profits and classifies financial risk for the harvest.
- **FastAPI Backend**: Provides modular, high-performance REST APIs for ML inference.
- **Next.js Frontend**: A dynamic, premium, and interactive user interface built with TailwindCSS and Framer Motion.
- **Dockerized**: Easy to deploy with `docker-compose`.

## Getting Started

### 1. Run via Docker Compose (Recommended)
Make sure Docker Desktop is running.
```bash
docker-compose up --build
```
- Frontend: [http://localhost:3000](http://localhost:3000)
- Backend API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### 2. Run Locally (Development)

**Backend:**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Repository Structure
- `backend/`: FastAPI application and API routes.
- `frontend/`: Next.js frontend web app.
- `models/`: Serialized ML models (`.joblib` format).
- `scripts/`: Python scripts for data acquisition, feature engineering, and model training.
- `tests/`: Automated unit tests for API and ML logic.
- `data/`: Raw and processed agricultural datasets.
