from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import pandas as pd
import joblib
import json
import os
from backend.preprocessing.log_analysis import analyze_logs
from backend.preprocessing.raw_to_csv import raw_to_csv

app = FastAPI(title="Cyber Threat System API")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
ALERTS_DIR = os.path.join(BASE_DIR, "alerts")
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve the models folder for images (confusion matrix, etc.)
os.makedirs(MODELS_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=MODELS_DIR), name="static")

class PredictionRequest(BaseModel):
    login_time: str
    usb_inserted: int
    failed_login_count: int
    download_size: float
    unusual_pc: int

class PredictionResponse(BaseModel):
    is_anomaly: bool
    is_threat: bool
    message: str

@app.get("/")
def home():
    return {"message": "Cyber Threat System is running"}

@app.get("/alerts")
def get_alerts():
    alerts_file = os.path.join(ALERTS_DIR, "recent_alerts.json")
    if os.path.exists(alerts_file):
        with open(alerts_file, "r") as f:
            return json.load(f)
    return []

@app.get("/info")
def get_info():
    report_file = os.path.join(MODELS_DIR, "evaluation_report.txt")
    report = "Report not found. Run model first."
    if os.path.exists(report_file):
        with open(report_file, "r") as f:
            report = f.read()

    sample_file = os.path.join(DATASETS_DIR, "sample_dataset.csv")
    sample_data = []
    if os.path.exists(sample_file):
        df = pd.read_csv(sample_file)
        sample_data = df.head(5).to_dict(orient="records")

    return {
        "preprocessing": "Data was cleaned from raw email logs. Extracted download size, simulated USB insertions from attachments, derived late_night login behavior, and tracked unusual PCs using grouping.",
        "features": ["late_night", "usb_inserted", "failed_login_count", "download_size", "unusual_pc"],
        "eval_report": report,
        "sample_data": sample_data
    }

@app.get("/preprocess")
def preprocess_logs():
    logs_file = os.path.join(DATASETS_DIR, "logs.csv")
    if not os.path.exists(logs_file):
        return {"error": "logs.csv not found in backend/datasets"}
    return analyze_logs(logs_file)

@app.post("/preprocess/raw-to-csv")
def preprocess_raw_to_csv():
    raw_file = os.path.join(DATASETS_DIR, "raw.log")
    csv_file = os.path.join(DATASETS_DIR, "logs.csv")
    if not os.path.exists(raw_file):
        return {
            "error": "raw.log not found in backend/datasets",
            "example": "Use backend/datasets/example_raw.log as a template."
        }
    rows = raw_to_csv(raw_file, csv_file)
    return {"rows_converted": rows, "output": "backend/datasets/logs.csv"}

@app.post("/predict", response_model=PredictionResponse)
def predict(data: PredictionRequest):
    # Load Models dynamically 
    try:
        dt_model = joblib.load(os.path.join(MODELS_DIR, "decision_tree.pkl"))
        iso_model = joblib.load(os.path.join(MODELS_DIR, "isolation_forest.pkl"))
    except Exception as e:
        return {"is_anomaly": False, "is_threat": False, "message": "Models not found. Train first."}
    
    # Extract 'late_night' from login_time string (e.g. '01/02/2010 03:15:00')
    try:
        hour = pd.to_datetime(data.login_time).hour
        late_night = 1 if hour > 22 or hour < 5 else 0
    except:
        late_night = 0
        
    features = pd.DataFrame([{
        "late_night": late_night,
        "usb_inserted": data.usb_inserted,
        "failed_login_count": data.failed_login_count,
        "download_size": data.download_size,
        "unusual_pc": data.unusual_pc
    }])
    
    # Predictions
    anomaly_pred = iso_model.predict(features)[0] # -1 if anomaly, 1 if normal
    threat_pred = dt_model.predict(features)[0]   # 1 if threat, 0 if normal
    
    is_anomaly = True if anomaly_pred == -1 else False
    is_threat = True if threat_pred == 1 else False
    
    msg = "Normal behavior."
    if is_threat:
        msg = "HIGH RISK THREAT DETECTED!"
    elif is_anomaly:
        msg = "Anomalous behavior detected, but not a confirmed threat."
        
    return {
        "is_anomaly": is_anomaly,
        "is_threat": is_threat,
        "message": msg
    }
