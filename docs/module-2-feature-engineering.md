Module 2: Feature Engineering and Behavior Signals
==================================================




Goal
----
Convert raw log fields into meaningful behavioral features that capture risk patterns.

Inputs
------
- Prepared dataset: backend/datasets/logs.csv

Outputs
-------
- Engineered features used by models:
  - late_night
  - usb_inserted
  - failed_login_count
  - download_size
  - unusual_pc

Key Steps
---------
1) Extract login hour and derive late_night
2) Compute unusual_pc per user using most common device
3) Validate feature distributions and ranges

Data-Mining Use Case
--------------------
Feature engineering captures behavior patterns that are not explicit in raw logs, enabling
both supervised and unsupervised models to recognize riskier activity profiles.

Where in Code
-------------
- notebooks/threat_model.py
- backend/preprocessing/log_analysis.py

Validation Checklist
--------------------
- late_night and unusual_pc are binary
- download_size and failed_login_count are numeric
- No missing values in feature columns
