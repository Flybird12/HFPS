from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import joblib
import numpy as np
import sqlite3
from datetime import datetime

# -----------------------------
# App Setup
# -----------------------------
app = FastAPI(title="HFPS ML API")

# -----------------------------
# CORS (for React)
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:3000",
    "http://127.0.0.1:3000"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Load trained model
# -----------------------------
model = joblib.load("models/hfps_model.pkl")

# Feature names (MUST match training order)
feature_names = ["Workload", "Mental_Fatigue", "Designation", "WFH"]

# -----------------------------
# Database Setup (SQLite)
# -----------------------------
conn = sqlite3.connect("hfps.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    workload REAL,
    mental_fatigue REAL,
    designation INTEGER,
    wfh INTEGER,
    risk_probability REAL,
    risk_level TEXT,
    timestamp TEXT
)
""")
conn.commit()

# -----------------------------
# Request / Response Models
# -----------------------------
class HFPSInput(BaseModel):
    workload: float
    mental_fatigue: float
    designation: int
    wfh: int   # 1 = Yes, 0 = No


class HFPSOutput(BaseModel):
    risk_probability: float
    risk_level: str
    top_factors: List[str]

# -----------------------------
# Routes
# -----------------------------
@app.get("/")
def root():
    return {"message": "HFPS API is running"}


# -----------------------------
# PREDICT + SAVE + EXPLAIN
# -----------------------------
@app.post("/predict", response_model=HFPSOutput)
def predict(data: HFPSInput):
    X = np.array([[ 
        data.workload, 
        data.mental_fatigue, 
        data.designation, 
        data.wfh
    ]])

    # Prediction
    prob = model.predict_proba(X)[0][1]

    if prob < 0.3:
        level = "LOW"
    elif prob < 0.6:
        level = "MEDIUM"
    else:
        level = "HIGH"

    # -----------------------------
    # Explainability (Feature Importance)
    # -----------------------------
    importances = model.feature_importances_

    contributions = list(zip(feature_names, importances))
    contributions = sorted(contributions, key=lambda x: x[1], reverse=True)

    top_factors = [
        f"{name} ({round(score * 100, 2)}%)"
        for name, score in contributions
    ]

    risk_percent = round(prob * 100, 2)

    # -----------------------------
    # SAVE TO DATABASE
    # -----------------------------
    cursor.execute("""
    INSERT INTO predictions 
    (workload, mental_fatigue, designation, wfh, risk_probability, risk_level, timestamp)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        data.workload,
        data.mental_fatigue,
        data.designation,
        data.wfh,
        risk_percent,
        level,
        datetime.now().isoformat()
    ))
    conn.commit()

    return {
        "risk_probability": risk_percent,
        "risk_level": level,
        "top_factors": top_factors
    }


# -----------------------------
# HISTORY ENDPOINT
# -----------------------------
@app.get("/history")
def get_history():
    cursor.execute("""
        SELECT workload, mental_fatigue, designation, wfh,
               risk_probability, risk_level, timestamp
        FROM predictions
        ORDER BY id DESC
        LIMIT 20
    """)
    
    rows = cursor.fetchall()

    history = []
    for r in rows:
        history.append({
            "workload": r[0],
            "mental_fatigue": r[1],
            "designation": r[2],
            "wfh": r[3],
            "risk_probability": r[4],
            "risk_level": r[5],
            "timestamp": r[6]
        })

    return {"history": history}


# -----------------------------
# FORECAST ENDPOINT (FUTURE RISK)
# -----------------------------
@app.get("/forecast")
def forecast_risk():
    cursor.execute("""
        SELECT risk_probability
        FROM predictions
        ORDER BY id DESC
        LIMIT 10
    """)
    
    rows = cursor.fetchall()

    if len(rows) < 3:
        return {
            "message": "Not enough data for forecast",
            "future_risk_estimate": None
        }

    # Oldest → Newest
    risks = [r[0] for r in rows][::-1]

    # Simple trend calculation
    trend_change = risks[-1] - risks[0]

    # Simple linear projection
    future_estimate = risks[-1] + (trend_change / len(risks))

    return {
        "recent_risks": risks,
        "trend_change": round(trend_change, 2),
        "future_risk_estimate": round(future_estimate, 2)
    }