"""
Django settings for the Financial Fraud Detection System.
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: change this before deploying anywhere public.
SECRET_KEY = "django-insecure-change-this-key-before-deployment-fyp-2026"

# SECURITY WARNING: keep DEBUG=True only for local development/demo.
DEBUG = True

ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "detection",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "fraud_detector.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "fraud_detector.wsgi.application"
ASGI_APPLICATION = "fraud_detector.asgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Lagos"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Project-specific settings ---

# Folder containing the trained model, scaler, and feature column list
# (produced by model_training/compare_models.py)
ML_MODELS_DIR = BASE_DIR / "ml_models"

# Classification threshold: a transaction is flagged as fraud when its
# predicted fraud probability is >= this value. Lowering it increases
# recall (catches more fraud) at the cost of more false positives.
# Default 0.5 is the standard threshold; the trained Random Forest model
# achieved Recall=0.73, Precision=0.88 at this threshold on the test set.
FRAUD_THRESHOLD = 0.5

# Where bulk-upload result CSVs are written so users can download them
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# Max rows shown directly in the bulk results table (full results still
# available via CSV download regardless of this limit)
BULK_RESULTS_DISPLAY_LIMIT = 200
