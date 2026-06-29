from django.contrib import admin
from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("id", "source", "amount", "predicted_class", "fraud_probability", "checked_at")
    list_filter = ("source", "predicted_class")
    ordering = ("-checked_at",)
