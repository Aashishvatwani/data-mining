Module 1: Data Preparation and Log Normalization
===============================================




Goal
----
Transform raw log data into a consistent, analysis-ready dataset that can be safely used for modeling.

Inputs
------
- Raw dataset: backend/datasets/email.csv (user-provided)
- Example template: backend/datasets/example_logs.csv

Outputs
-------
- Prepared dataset: backend/datasets/logs.csv
- Sample subset: backend/datasets/sample_dataset.csv

Key Steps
---------
1) Validate columns and apply schema normalization
2) Clean or coerce types (timestamps, numeric values)
3) Ensure missing fields are handled consistently
4) Output a stable CSV for downstream modeling

Data-Mining Use Case
--------------------
Data preparation is essential for reducing noise, enforcing a consistent schema, and ensuring that
models learn from meaningful signals rather than missing or malformed values.

Where in Code
-------------
- prepare_data.py

Validation Checklist
--------------------
- logs.csv includes: user, login_time, usb_inserted, failed_login_count, download_size, pc, is_threat
- Rows are non-empty and timestamps parse without errors
