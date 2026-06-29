# Financial Fraud Detection System — Django Web App

## ⚠️ Please read this first
I don't have internet access in my working environment, so I could not
`pip install django` or actually run this server myself. I wrote and
reviewed the code carefully (it follows standard, well-tested Django
patterns), but it has NOT been executed end-to-end on my side. Please
run it locally and **paste me the exact error message** if anything
breaks — that's much faster for me to fix than guessing.

What I *did* run and verify: the model training script, on your real
dataset, producing real metrics (see below).

## Setup
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py makemigrations detection
python manage.py migrate
python manage.py createsuperuser   # optional, for /admin/ access
python manage.py runserver
```
Then open http://127.0.0.1:8000/

## What's in this project

```
fraud_detector_app/
├── manage.py
├── requirements.txt
├── ml_models/              <- your trained Random Forest + scaler (already trained on your real data)
├── fraud_detector/         <- Django project settings/urls
└── detection/               <- the app: models, views, forms, templates, ml_utils
```

## Pages
- **Dashboard** (`/`) — total checks, fraud count/rate, a fraud-vs-legit chart, and a 14-day trend chart.
- **Check Transaction** (`/check/`) — manual single-transaction form. See note below on fields.
- **Bulk Upload** (`/bulk-upload/`) — upload a CSV, get every row scored, download full results.
- **History** (`/history/`) — every check ever made, filterable, paginated.

## Important: why the manual form only has Amount, Time, and "Advanced" fields
Your dataset (the real Kaggle Credit Card Fraud set) only contains
`Time`, `V1`–`V28` (anonymized/PCA features), and `Amount` — there's
no merchant, location, or user ID, because the original bank stripped
those out for privacy before publishing it. So the manual check form:
- Asks for Amount and Time (the only meaningful fields a human can reason about)
- Hides V1–V28 behind an "Advanced" collapsible, defaulting to 0
- Has "Load a real legitimate/fraud transaction" buttons that pull an
  actual row from your dataset so you have something realistic to demo

This is worth a sentence in your Chapter 3 (System Design) or Chapter 5
(Limitations) — it's a genuine, defensible constraint of the dataset,
not a bug.

## Model performance (real results, on your actual dataset)
Ran on your full 284,807-row dataset (473 fraud after de-duplication),
80/20 stratified split:

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Logistic Regression | 0.975 | 0.056 | **0.874** | 0.105 | 0.966 |
| Decision Tree | 0.995 | 0.232 | 0.779 | 0.357 | 0.889 |
| **Random Forest (deployed)** | 0.999 | **0.885** | 0.726 | **0.798** | **0.975** |

Random Forest was selected and deployed because it gives the best
balance of precision and recall (F1). Worth discussing in your write-up:
Logistic Regression catches more fraud (87% recall) but at the cost of
flagging ~1,400 legitimate transactions as fraud out of every ~56,700 —
that's the precision/recall trade-off central to fraud detection, and
exactly the kind of nuance your Chapter 2 literature review flagged as
often missing from other studies.

XGBoost wasn't available in my sandbox (no internet to install it). If
you want it in your comparison table, `pip install xgboost` locally
and re-run `model_training/compare_models.py` — it'll automatically
include XGBoost in the comparison and re-select the best model if it wins.

## Adjusting the fraud threshold
`FRAUD_THRESHOLD` in `fraud_detector/settings.py` (default 0.5) controls
the cutoff. Lowering it (e.g. to 0.3) increases recall (catches more
fraud) at the cost of more false positives — a good "future work" or
"recommendations" point for Chapter 5.

## Retraining the model
The `model_training/` folder (outside the Django app) has the script
that produced `ml_models/best_model.pkl`. Run it again any time your
data or approach changes:
```bash
cd model_training
python3 compare_models.py
```
Then copy `best_model.pkl`, `scaler.pkl`, `feature_cols.pkl` into
`fraud_detector_app/ml_models/` to update the live app.
