Module 4: Unsupervised Anomaly Detection (Isolation Forest)
==========================================================



Goal
----
Detect rare or unexpected behaviors without relying on labels.

Inputs
------
- Feature matrix from logs.csv

Outputs
-------
- Model: backend/models/isolation_forest.pkl
- Chart: backend/models/anomaly_distribution.png
- Alerts: backend/alerts/recent_alerts.json

Key Steps
---------
1) Train Isolation Forest with a defined contamination rate
2) Flag anomalies and generate alerts
3) Save anomaly distribution visualization

Data-Mining Use Case
--------------------
Unsupervised models identify unusual behavior that may not exist in labeled training data,
helping detect new or emerging threats.

Where in Code
-------------
- notebooks/threat_model.py

Validation Checklist
--------------------
- anomaly_distribution.png is generated
- recent_alerts.json contains anomaly entries
