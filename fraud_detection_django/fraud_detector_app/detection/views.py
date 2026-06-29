import json
import os
import uuid
from datetime import timedelta

import pandas as pd
from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.db.models.functions import TruncDay
from django.http import FileResponse, Http404
from django.shortcuts import render
from django.utils import timezone

from . import ml_utils
from .forms import TransactionCheckForm, BulkUploadForm
from .models import Transaction

SAMPLES_PATH = os.path.join(os.path.dirname(__file__), "sample_transactions.json")
with open(SAMPLES_PATH) as f:
    SAMPLE_TRANSACTIONS = json.load(f)


def dashboard(request):
    total = Transaction.objects.count()
    fraud_count = Transaction.objects.filter(predicted_class=1).count()
    legit_count = total - fraud_count
    fraud_rate = (fraud_count / total * 100) if total else 0

    # Last 14 days of activity, grouped by day
    since = timezone.now() - timedelta(days=14)
    daily = (
        Transaction.objects.filter(checked_at__gte=since)
        .annotate(day=TruncDay("checked_at"))
        .values("day")
        .annotate(
            fraud=Count("id", filter=Q(predicted_class=1)),
            legit=Count("id", filter=Q(predicted_class=0)),
        )
        .order_by("day")
    )
    daily_labels = [d["day"].strftime("%b %d") for d in daily]
    daily_fraud = [d["fraud"] for d in daily]
    daily_legit = [d["legit"] for d in daily]

    recent = Transaction.objects.all()[:8]

    context = {
        "total": total,
        "fraud_count": fraud_count,
        "legit_count": legit_count,
        "fraud_rate": round(fraud_rate, 2),
        "pie_data": json.dumps({"fraud": fraud_count, "legit": legit_count}),
        "trend_labels": json.dumps(daily_labels),
        "trend_fraud": json.dumps(daily_fraud),
        "trend_legit": json.dumps(daily_legit),
        "recent": recent,
    }
    return render(request, "detection/dashboard.html", context)


def manual_check(request):
    result = None

    if request.method == "POST":
        form = TransactionCheckForm(request.POST)
        if form.is_valid():
            time_value = form.cleaned_data["time_value"]
            amount = form.cleaned_data["amount"]
            v_values = form.get_v_values()

            predicted_class, probability = ml_utils.predict_single(time_value, amount, v_values)

            Transaction.objects.create(
                source="manual",
                time_value=time_value,
                amount=amount,
                predicted_class=predicted_class,
                fraud_probability=probability,
            )

            result = {
                "risk_label": "High" if predicted_class == 1 else "Low",
                "probability": round(probability * 100, 2),
                "amount": amount,
            }
    else:
        initial = {}
        sample_key = request.GET.get("sample")
        if sample_key in ("fraud", "legit"):
            sample = SAMPLE_TRANSACTIONS[sample_key][0]
            initial = {"time_value": sample["Time"], "amount": sample["Amount"]}
            initial.update({f"V{i}": sample[f"V{i}"] for i in range(1, 29)})
        form = TransactionCheckForm(initial=initial)

    return render(request, "detection/manual_check.html", {"form": form, "result": result})


def bulk_upload(request):
    if request.method == "POST":
        form = BulkUploadForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = form.cleaned_data["csv_file"]
            batch_label = form.cleaned_data["batch_label"] or f"Batch {timezone.now().strftime('%Y-%m-%d %H:%M')}"

            try:
                df = pd.read_csv(csv_file)
            except Exception as e:
                messages.error(request, f"Could not read CSV file: {e}")
                return render(request, "detection/bulk_upload.html", {"form": form})

            try:
                result_df = ml_utils.predict_batch(df)
            except ValueError as e:
                messages.error(request, str(e))
                return render(request, "detection/bulk_upload.html", {"form": form})

            # Save every row as a Transaction so it feeds the dashboard/history
            transactions = [
                Transaction(
                    source="bulk",
                    time_value=row.get("Time", 0.0),
                    amount=row.get("Amount", 0.0),
                    predicted_class=int(row["predicted_class"]),
                    fraud_probability=float(row["fraud_probability"]),
                    batch_label=batch_label,
                )
                for _, row in result_df.iterrows()
            ]
            Transaction.objects.bulk_create(transactions)

            # Save the full results CSV for download
            os.makedirs(settings.MEDIA_ROOT / "bulk_results", exist_ok=True)
            filename = f"{uuid.uuid4().hex}.csv"
            filepath = settings.MEDIA_ROOT / "bulk_results" / filename
            result_df.to_csv(filepath, index=False)

            summary = {
                "batch_label": batch_label,
                "total_rows": len(result_df),
                "fraud_flagged": int(result_df["predicted_class"].sum()),
                "download_filename": filename,
                "preview": result_df.sort_values("fraud_probability", ascending=False)
                .head(settings.BULK_RESULTS_DISPLAY_LIMIT)
                .to_dict("records"),
            }
            return render(request, "detection/bulk_results.html", {"summary": summary})
    else:
        form = BulkUploadForm()

    return render(request, "detection/bulk_upload.html", {"form": form})


def download_bulk_results(request, filename):
    filepath = settings.MEDIA_ROOT / "bulk_results" / filename
    if not filepath.exists():
        raise Http404("Results file not found or has expired.")
    return FileResponse(open(filepath, "rb"), as_attachment=True, filename="fraud_check_results.csv")


def history(request):
    qs = Transaction.objects.all()

    source = request.GET.get("source")
    if source in ("manual", "bulk"):
        qs = qs.filter(source=source)

    risk = request.GET.get("risk")
    if risk == "fraud":
        qs = qs.filter(predicted_class=1)
    elif risk == "legit":
        qs = qs.filter(predicted_class=0)

    paginator = Paginator(qs, 25)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "detection/history.html", {"page_obj": page_obj, "source": source, "risk": risk})
