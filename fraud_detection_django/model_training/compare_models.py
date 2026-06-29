"""
compare_models.py
-------------------
what i did here is training and compairing Logistic Regression, Decision Tree, Random Forest
on the (real Kaggle Credit Card Fraud dataset).

This produces the comparative results table for my Chapter 4
(Objective: "Compare the models to determine the most effective
algorithm"). The best model (by recall + F1 balance) is saved for
use in the Django app.

Run:
    python3 compare_models.py
Input:
    creditcard.csv (place it in the same folder, or edit DATA_PATH below)
Output:
    results_table.csv          -- metrics for every model, for your report
    best_model.pkl              -- the selected model
    scaler.pkl                  -- fitted StandardScaler for Time/Amount
"""

import pandas as pd
import numpy as np
import time
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix
)
import joblib

DATA_PATH = "creditcard.csv"

print("Loading dataset...")
df = pd.read_csv(DATA_PATH)
df = df.drop_duplicates()
print(f"Rows after removing duplicates: {len(df)}")
print(f"Fraud cases: {df['Class'].sum()} ({df['Class'].mean()*100:.3f}%)")

# Scale Time and Amount (V1-V28 are already PCA-scaled by the dataset creators)
scaler = StandardScaler()
df[["Time", "Amount"]] = scaler.fit_transform(df[["Time", "Amount"]])

feature_cols = [c for c in df.columns if c != "Class"]
X = df[feature_cols]
y = df["Class"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Train: {len(X_train)} | Test: {len(X_test)}")

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000, class_weight="balanced", random_state=42
    ),
    "Decision Tree": DecisionTreeClassifier(
        max_depth=10, class_weight="balanced", random_state=42
    ),
    "Random Forest": RandomForestClassifier(
        n_estimators=150, max_depth=12, class_weight="balanced",
        random_state=42, n_jobs=-1
    ),
}

try:
    from xgboost import XGBClassifier
    scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()
    models["XGBoost"] = XGBClassifier(
        n_estimators=150, max_depth=6, scale_pos_weight=scale_pos_weight,
        random_state=42, eval_metric="logloss", n_jobs=-1
    )
except ImportError:
    print("xgboost not installed -- skipping (pip install xgboost to include it)")

results = []
fitted_models = {}

for name, model in models.items():
    print(f"\nTraining {name}...")
    start = time.time()
    model.fit(X_train, y_train)
    elapsed = time.time() - start

    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]

    metrics = {
        "Model": name,
        "Accuracy": accuracy_score(y_test, y_pred),
        "Precision": precision_score(y_test, y_pred),
        "Recall": recall_score(y_test, y_pred),
        "F1-Score": f1_score(y_test, y_pred),
        "ROC-AUC": roc_auc_score(y_test, y_proba),
        "Train Time (s)": round(elapsed, 2),
    }
    results.append(metrics)
    fitted_models[name] = model

    cm = confusion_matrix(y_test, y_pred)
    print(f"  Accuracy={metrics['Accuracy']:.4f} Precision={metrics['Precision']:.4f} "
          f"Recall={metrics['Recall']:.4f} F1={metrics['F1-Score']:.4f} ROC-AUC={metrics['ROC-AUC']:.4f}")
    print(f"  Confusion matrix: TN={cm[0][0]} FP={cm[0][1]} FN={cm[1][0]} TP={cm[1][1]}")

results_df = pd.DataFrame(results).sort_values("Recall", ascending=False)
results_df.to_csv("results_table.csv", index=False)

print("\n=== Final Comparison (sorted by Recall) ===")
print(results_df.to_string(index=False))

# Select best model: prioritize Recall, use F1 as tiebreaker
results_df["score"] = results_df["Recall"] * 0.6 + results_df["F1-Score"] * 0.4
best_name = results_df.sort_values("score", ascending=False).iloc[0]["Model"]
best_model = fitted_models[best_name]

print(f"\nBest model selected: {best_name}")
joblib.dump(best_model, "best_model.pkl")
joblib.dump(scaler, "scaler.pkl")
joblib.dump(feature_cols, "feature_cols.pkl")
print("Saved best_model.pkl, scaler.pkl, feature_cols.pkl")
