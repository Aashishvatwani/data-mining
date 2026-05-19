Module 3: Supervised Learning (Decision Tree + Alternatives)
===========================================================



Goal
----
Train a classifier to predict known threat labels and compare algorithm accuracy.

Inputs
------
- Feature matrix from logs.csv
- Label: is_threat

Outputs
-------
- Model: backend/models/decision_tree.pkl
- Evaluation report: backend/models/evaluation_report.txt
- Charts:
  - confusion_matrix.png
  - feature_importance.png
  - decision_tree.png
- Algorithm accuracy comparison:
  - Decision Tree
  - Random Forest
  - Gradient Boosting
  - Logistic Regression

Key Steps
---------
1) Train the Decision Tree model
2) Compare accuracy with additional algorithms
3) Save evaluation metrics and visuals

Data-Mining Use Case
--------------------
Supervised learning uses labeled examples to detect known threat signatures and provides
transparent feature importance for auditability.

Where in Code
-------------
- notebooks/threat_model.py

Validation Checklist
--------------------
- Decision Tree model saved to backend/models
- evaluation_report.txt includes comparison section
- decision_tree.png is visible in the frontend
