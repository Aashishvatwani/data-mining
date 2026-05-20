import pandas as pd
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import IsolationForest
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

def main():
    # MODULE 1: Data Ingestion + Inspection
    # Purpose: Load the dataset, validate its structure, and capture a sample for the UI.
    # Functions used: pd.read_csv (load), df.head/df.info (inspect), df.sample/to_csv (sample export)
    # STAGE 6 - LOAD DATA
    # Ensure you have your dataset in the correct path. Replace "datasets/logs.csv" with your actual file.
    try:
        df = pd.read_csv("backend/datasets/logs.csv")
    except FileNotFoundError:
        print("Dataset not found. Please place 'logs.csv' in the 'backend/datasets' folder.")
        # Creating dummy data exactly matching your flow so the script runs
        df = pd.DataFrame({
            "user": ["alice", "bob", "charlie", "dave", "eve"],
            "login_time": ["2026-05-19 14:00:00", "2026-05-19 03:00:00", "2026-05-19 09:30:00", "2026-05-19 12:00:00", "2026-05-19 23:30:00"],
            "usb_inserted": [0, 1, 0, 0, 1],
            "is_threat": [0, 1, 0, 0, 1]
        })
    
    print("--- STAGE 6 & 7: DATA INSPECTION ---")
    print(df.head())
    print(df.columns)
    print(df.info())
    
    # MODULE 2: Feature Engineering
    # Purpose: Derive behavior signals (late-night activity, unusual PC) used by models.
    # Functions used: pd.to_datetime (parse), dt.hour (hour extraction), groupby/mode (most common PC),
    #                df.apply (row-wise unusual_pc), list selection for feature matrix.
    # STAGE 8 - FEATURE ENGINEERING
    # Save a sample of the dataset used
    import os
    sample_path = "backend/datasets/sample_dataset.csv"
    os.makedirs("backend/datasets", exist_ok=True)
    df.sample(min(100, len(df))).to_csv(sample_path, index=False)
    print(f"Sample dataset saved to {sample_path}")
    
    print("\n--- STAGE 8: FEATURE ENGINEERING ---")
    df['hour'] = pd.to_datetime(df['login_time']).dt.hour
    df['late_night'] = df['hour'].apply(lambda x: 1 if x > 22 or x < 5 else 0)
    
    # Feature: unusual_pc
    # Calculate the most frequently used PC for each user
    most_common_pc = df.groupby('user')['pc'].agg(lambda x: x.mode()[0])
    # Identify if the user is using a PC other than their primary one
    df['unusual_pc'] = df.apply(lambda row: 0 if row['pc'] == most_common_pc[row['user']] else 1, axis=1)
    
    print("Features extracted: 'hour', 'late_night', 'unusual_pc'")
    print(df[['login_time', 'late_night', 'failed_login_count', 'download_size', 'unusual_pc']].head())
    
    # MODULE 3: Supervised Learning + Evaluation
    # Purpose: Train a Decision Tree, compare algorithms, and export metrics + charts.
    # Functions used: train_test_split (holdout), DecisionTreeClassifier.fit/predict,
    #                accuracy_score/classification_report (evaluation),
    #                confusion_matrix + seaborn heatmap (visualization),
    #                plot_tree (model diagram), joblib.dump (model persistence).
    # STAGE 9 & 10 - BUILD FIRST MODEL & EVALUATE
    print("\n--- STAGE 9 & 10: DECISION TREE ---")
    X = df[['late_night', 'usb_inserted', 'failed_login_count', 'download_size', 'unusual_pc']]
    y = df['is_threat']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    cls = DecisionTreeClassifier(class_weight="balanced", max_depth=6, min_samples_leaf=8, random_state=42)
    cls.fit(X_train, y_train)
    predictions = cls.predict(X_test)
    
    print("Accuracy Score:", accuracy_score(y_test, predictions))
    print("Classification Report:\n", classification_report(y_test, predictions, zero_division=0))
    
    # Compare multiple algorithms (accuracy only)
    candidates = {
        "DecisionTree": cls,
        "RandomForest": RandomForestClassifier(n_estimators=200, random_state=42, class_weight="balanced"),
        "GradientBoosting": GradientBoostingClassifier(random_state=42),
        "LogisticRegression": LogisticRegression(max_iter=2000, class_weight="balanced")
    }
    algo_scores = {}
    for name, model in candidates.items():
        if name != "DecisionTree":
            model.fit(X_train, y_train)
        algo_scores[name] = accuracy_score(y_test, model.predict(X_test))

    # Save Decision Tree Model
    models_dir = "backend/models"
    os.makedirs(models_dir, exist_ok=True)
    joblib.dump(cls, os.path.join(models_dir, "decision_tree.pkl"))
    print(f"Decision Tree model saved to {models_dir}/decision_tree.pkl")
    
    # --- SAVE METRICS AND CHARTS ---
    # 1. Save Text Metrics
    acc = accuracy_score(y_test, predictions)
    report = classification_report(y_test, predictions, zero_division=0)
    with open(os.path.join(models_dir, "evaluation_report.txt"), "w") as f:
        f.write("--- DECISION TREE EVALUATION ---\n")
        f.write(f"Accuracy Score: {acc}\n\n")
        f.write(f"Classification Report:\n{report}\n")
        f.write("\n--- ALGORITHM COMPARISON (Accuracy) ---\n")
        for name, score in sorted(algo_scores.items(), key=lambda x: x[1], reverse=True):
            f.write(f"{name}: {score:.4f}\n")
    print(f"Metrics saved to {models_dir}/evaluation_report.txt")
    
    # 2. Save Confusion Matrix Chart
    plt.figure(figsize=(6, 4))
    cm = confusion_matrix(y_test, predictions)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
    plt.title('Decision Tree Confusion Matrix')
    plt.ylabel('Actual Truth')
    plt.xlabel('Model Prediction')
    plt.tight_layout()
    plt.savefig(os.path.join(models_dir, "confusion_matrix.png"))
    plt.close()
    
    # 3. Save Feature Importance Chart
    plt.figure(figsize=(8, 5))
    sns.barplot(x=cls.feature_importances_, y=X.columns, palette='viridis')
    plt.title('Which Behaviors Are Most Important? (Decision Tree)')
    plt.tight_layout()
    plt.savefig(os.path.join(models_dir, "feature_importance.png"))
    plt.close()

    # 3b. Save Decision Tree Diagram
    plt.figure(figsize=(14, 8))
    plot_tree(
        cls,
        feature_names=X.columns.tolist(),
        class_names=["Normal", "Threat"],
        filled=True,
        rounded=True,
        max_depth=4
    )
    plt.title('Decision Tree Diagram (Depth 4)')
    plt.tight_layout()
    plt.savefig(os.path.join(models_dir, "decision_tree.png"))
    plt.close()
    
    # MODULE 4: Unsupervised Detection + Alerts
    # Purpose: Detect anomalies with Isolation Forest and generate alert artifacts.
    # Functions used: IsolationForest.fit_predict (anomaly labels), countplot (distribution),
    #                json.dump (alerts export).
    # STAGE 11 - ANOMALY DETECTION
    print("\n--- STAGE 11: ISOLATION FOREST ---")
    iso = IsolationForest(contamination=0.05, random_state=42)
    df['anomaly'] = iso.fit_predict(X)
    
    # Save Isolation Forest Model
    joblib.dump(iso, os.path.join(models_dir, "isolation_forest.pkl"))
    print(f"Isolation Forest model saved to {models_dir}/isolation_forest.pkl")
    
    # 4. Save Anomaly Distribution Chart
    plt.figure(figsize=(6, 4))
    sns.countplot(x=df['anomaly'], palette='Set1')
    plt.title('Isolation Forest Anomalies (1 = Normal, -1 = Threat)')
    plt.tight_layout()
    plt.savefig(os.path.join(models_dir, "anomaly_distribution.png"))
    plt.close()
    
    # STAGE 12 - BUILD SIMPLE ALERTS
    print("\n--- STAGE 12: ALERTS ---")
    import json
    import os
    
    alerts_list = []
    for index, row in df.iterrows():
        if row['anomaly'] == -1:
            message = f"⚠ Suspicious User Detected: {row['user']} at {row['login_time']}"
            print(message)
            alerts_list.append({
                "user": row['user'],
                "time": row['login_time'],
                "message": message
            })
            
    # Store alerts to the alerts folder
    alerts_dir = "backend/alerts"
    os.makedirs(alerts_dir, exist_ok=True)
    with open(os.path.join(alerts_dir, "recent_alerts.json"), "w") as f:
        json.dump(alerts_list, f, indent=4)
        
    print(f"Alerts successfully stored in {os.path.join(alerts_dir, 'recent_alerts.json')}")

if __name__ == "__main__":
    main()
