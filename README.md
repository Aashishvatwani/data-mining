Cyber Threat System
===================

Overview
--------
The Cyber Threat System is an end-to-end ML pipeline and dashboard for detecting suspicious user behavior.
It combines supervised classification (Decision Tree) with unsupervised anomaly detection (Isolation Forest),
then exposes predictions and metrics through a FastAPI backend and a React frontend.

Inspiration
-----------
This project is inspired by insider-threat patterns seen in enterprise log data:
unusual login hours, large data transfers, repeated failed logins, and device changes.
The system simulates these behaviors in a realistic dataset and visualizes both model
performance and live prediction results.

Dataset
-------
Primary source:
- Input file: backend/datasets/email.csv (user-provided or downloaded from a public insider-threat dataset)

Generated dataset:
- Output file: backend/datasets/logs.csv
- Columns used by the models:
	- user
	- login_time
	- usb_inserted
	- failed_login_count
	- download_size
	- pc
	- is_threat (generated label)

Synthetic behavior injection:
- Late-night logins are injected to create realistic anomalies.
- Large downloads (multi-GB) are injected to simulate data exfiltration.
- Failed login counts are injected to simulate brute-force attempts.
- Unusual PC usage is injected to simulate identity/device anomalies.

Pipeline Summary
----------------
1) Data preparation
	 - Script: prepare_data.py
	 - Reads backend/datasets/email.csv and generates backend/datasets/logs.csv
	 - Adds realistic behavioral signals and a feature-driven threat label

2) Model training and artifacts
	 - Script: notebooks/threat_model.py
	 - Trains:
		 - Decision Tree (supervised)
		 - Isolation Forest (unsupervised)
		 - Additional model comparison (Random Forest, Gradient Boosting, Logistic Regression)
	 - Saves artifacts to backend/models:
		 - decision_tree.pkl
		 - isolation_forest.pkl
		 - evaluation_report.txt
		 - confusion_matrix.png
		 - feature_importance.png
		 - anomaly_distribution.png
		 - decision_tree.png

3) Backend API
	 - File: backend/app.py
	 - Endpoints:
		 - GET /info: returns preprocessing summary, features, report text, sample dataset rows
		 - GET /alerts: returns recent anomaly alerts
		 - POST /predict: returns anomaly and threat predictions for a single input
	 - Serves static artifacts under /static

4) Frontend dashboard
	 - File: frontend/src/App.jsx
	 - Tabs:
		 - Overview: pipeline summary and sample dataset table
		 - Model Metrics: evaluation report and charts
		 - Live Predictor: input form and model response

Component Details
-----------------
prepare_data.py
- Purpose: transform raw dataset into model-ready features.
- Key functions:
	- Injects late-night behavior into login_time
	- Generates download_size values and rare large downloads
	- Adds failed_login_count distribution
	- Injects unusual_pc behavior
	- Builds a realistic is_threat label based on risk signals

notebooks/threat_model.py
- Purpose: train models and produce evaluation artifacts.
- Key steps:
	- Feature engineering: late_night, unusual_pc
	- Decision Tree training and evaluation
	- Algorithm accuracy comparison (additional models)
	- Isolation Forest training
	- Charts: confusion matrix, feature importance, anomaly distribution, decision tree diagram

backend/app.py
- Purpose: API for predictions and metrics.
- Key logic:
	- Loads models from backend/models
	- Converts login_time to late_night feature
	- Returns prediction status and message
	- Serves charts as static assets

frontend/src/App.jsx
- Purpose: React dashboard UI.
- Key elements:
	- Fetches /info and displays evaluation report
	- Shows charts from /static
	- Predict form with presets (normal vs threat)

How to Run
----------
1) Prepare data
	 python prepare_data.py

2) Train models
	 python notebooks/threat_model.py

3) Start backend
	 uvicorn backend.app:app --reload

4) Start frontend
	 cd frontend
	 npm install
	 npm run dev

Open the UI:
- http://localhost:5173

Notes
-----
- If model outputs appear static, retrain after data regeneration.
- The Isolation Forest flags anomalies based on relative rarity in the dataset.
- Decision Tree diagram is limited to depth 4 for readability.

Project Structure
-----------------
backend/
	app.py
	alerts/
	datasets/
	models/
	preprocessing/
frontend/
	src/
notebooks/
	threat_model.py
prepare_data.py

Module Documentation
--------------------
- docs/module-1-data-prep.md
- docs/module-2-feature-engineering.md
- docs/module-3-supervised-learning.md
- docs/module-4-anomaly-detection.md
- docs/module-5-deployment-ui.md
