from django.db import models


class Transaction(models.Model):
    """
    Logs every transaction that has been checked through the system,
    whether entered manually or uploaded in bulk. This is what powers
    the dashboard stats/charts and the history page.
    """

    SOURCE_CHOICES = [
        ("manual", "Manual Entry"),
        ("bulk", "Bulk Upload"),
    ]

    source = models.CharField(max_length=10, choices=SOURCE_CHOICES)
    time_value = models.FloatField(help_text="Seconds elapsed since the first transaction in the dataset")
    amount = models.FloatField()
    predicted_class = models.IntegerField(help_text="0 = legitimate, 1 = fraud")
    fraud_probability = models.FloatField()
    batch_label = models.CharField(
        max_length=100, blank=True, default="",
        help_text="Groups rows uploaded together in the same bulk upload"
    )
    checked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-checked_at"]

    def __str__(self):
        risk = "FRAUD" if self.predicted_class == 1 else "Legit"
        return f"Txn #{self.id} - {risk} ({self.fraud_probability:.2%}) - {self.amount:,.2f}"

    @property
    def risk_label(self):
        return "High" if self.predicted_class == 1 else "Low"
