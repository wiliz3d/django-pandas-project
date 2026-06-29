"""
ml_utils.py
------------
Loads the trained model/scaler (produced by model_training/compare_models.py)
once per process and exposes simple predict functions for the views to use.
"""

import os
import joblib
import pandas as pd
from django.conf import settings

_model = None
_scaler = None
_feature_cols = None


def _load():
    global _model, _scaler, _feature_cols
    if _model is None:
        model_dir = settings.ML_MODELS_DIR
        _model = joblib.load(os.path.join(model_dir, "best_model.pkl"))
        _scaler = joblib.load(os.path.join(model_dir, "scaler.pkl"))
        _feature_cols = joblib.load(os.path.join(model_dir, "feature_cols.pkl"))
    return _model, _scaler, _feature_cols


def predict_single(time_value, amount, v_values):
    """
    v_values: dict like {'V1': 0.0, 'V2': 0.0, ..., 'V28': 0.0}
    Returns (predicted_class: int, fraud_probability: float)
    """
    model, scaler, feature_cols = _load()

    row = {col: 0.0 for col in feature_cols}
    row["Time"] = time_value
    row["Amount"] = amount
    for k, v in v_values.items():
        if k in row:
            row[k] = v

    df = pd.DataFrame([row])[feature_cols]
    df[["Time", "Amount"]] = scaler.transform(df[["Time", "Amount"]])

    proba = float(model.predict_proba(df)[0][1])
    predicted_class = int(proba >= settings.FRAUD_THRESHOLD)
    return predicted_class, proba


def predict_batch(df: pd.DataFrame) -> pd.DataFrame:
    """
    df must contain at least the required feature columns (Time, V1-V28, Amount).
    A 'Class' column, if present, is preserved but ignored for prediction.
    Returns a new DataFrame with 'predicted_class' and 'fraud_probability' columns added.
    """
    model, scaler, feature_cols = _load()

    missing = [c for c in feature_cols if c not in df.columns]
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(missing)}")

    work = df[feature_cols].copy()
    work[["Time", "Amount"]] = scaler.transform(work[["Time", "Amount"]])

    probs = model.predict_proba(work)[:, 1]
    preds = (probs >= settings.FRAUD_THRESHOLD).astype(int)

    result = df.copy()
    result["fraud_probability"] = probs
    result["predicted_class"] = preds
    return result
