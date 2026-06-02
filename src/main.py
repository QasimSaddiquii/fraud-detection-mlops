from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List
import joblib
import numpy as np
import os
from prometheus_fastapi_instrumentator import Instrumentator

# -- App init ----------------------------------------------------
app = FastAPI(
    title="Real-Time Fraud Detection API",
    description="MLops Project 4 - Hafiz Muhammad Qasim (SAP: 70145793)",
    version="1.0.0",
)

# -- Prometheus metrics endpoint (/metrics) ----------------------
Instrumentator().instrument(app).expose(app)

# -- Load model --------------------------------------------------
MODEL_PATH = os.getenv("MODEL_PATH", "models/fraud_model.pkl")
model = None

@app.on_event("startup")
async def load_model():
    global model
    if not os.path.exists(MODEL_PATH):
        raise RuntimeError(f"Model not found at {MODEL_PATH}")
    model = joblib.load(MODEL_PATH)
    print(f"✓ Model loaded from {MODEL_PATH}")

# -- Request schema ----------------------------------------------
class Transaction(BaseModel):
    """30 features in order: Time, V1, V2, ..., V28, Amount"""
    features: List[float] = Field(
        ...,
        min_length=30,
        max_length=30,
        description="30 values: [Time, V1-V28, Amount]"
    )

    class Config:
        json_schema_extra = {"example": {"features": [
            0.0, -1.36, -0.07, 2.54, 1.38, -0.34, 0.46, 0.24,
            0.18, 0.36, 0.09, -0.55, -0.62, -0.99, -0.31, 1.47,
            -0.47, 0.21, 0.02, 0.40, 0.25, -0.02, 0.28, -0.11,
            0.07, 0.13, -0.19, 0.13, -0.02, 149.62
        ]}}

# -- Endpoints ---------------------------------------------------
@app.get("/")
def root():
    return {
        "project": "Real-Time Fraud Detection System",
        "author": "Hafiz Muhammad Qasim",
        "sap_id": "70145793",
        "version": "1.0.0",
        "docs": "/docs",
        "metrics": "/metrics",
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": model is not None}

@app.post("/predict")
def predict(transaction: Transaction):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        X = np.array(transaction.features).reshape(1, -1)
        prediction = int(model.predict(X)[0])
        probability = float(model.predict_proba(X)[0][1])
        
        return {
            "prediction": prediction,
            "label": "FRAUD" if prediction == 1 else "LEGITIMATE",
            "fraud_probability": round(probability, 4),
            "confidence": round(max(probability, 1 - probability), 4),
            "author": "Hafiz Muhammad Qasim",
            "sap_id": "70145793"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
