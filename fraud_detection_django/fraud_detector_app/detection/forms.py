from django import forms


class TransactionCheckForm(forms.Form):
    """
    Manual single-transaction check form.

    NOTE ON FIELDS: the source dataset (Kaggle Credit Card Fraud) only
    contains Time, Amount, and 28 PCA-anonymized features (V1-V28) --
    there is no merchant, location, or user ID in the real data, so
    those can't be offered as inputs here. Amount and Time are the
    two fields with real-world meaning; V1-V28 are shown as an
    "Advanced" section for completeness/demonstration, defaulting to 0.
    """

    time_value = forms.FloatField(
        label="Time (seconds since first transaction in the dataset)",
        initial=0,
        help_text="Use the 'Load a real sample' buttons below if unsure what to enter.",
    )
    amount = forms.FloatField(label="Transaction Amount", min_value=0, initial=0)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for i in range(1, 29):
            self.fields[f"V{i}"] = forms.FloatField(
                label=f"V{i}", required=False, initial=0.0
            )

    def get_v_values(self):
        return {f"V{i}": self.cleaned_data.get(f"V{i}") or 0.0 for i in range(1, 29)}


class BulkUploadForm(forms.Form):
    csv_file = forms.FileField(
        label="Transaction CSV file",
        help_text=(
            "Must contain columns: Time, V1-V28, Amount "
            "(same structure as the training dataset). A 'Class' column, "
            "if present, is ignored during prediction."
        ),
    )
    batch_label = forms.CharField(
        label="Batch label (optional)",
        required=False,
        max_length=100,
        help_text="A name to identify this upload in the history, e.g. 'June payroll batch'.",
    )

    def clean_csv_file(self):
        file = self.cleaned_data["csv_file"]
        if not file.name.lower().endswith(".csv"):
            raise forms.ValidationError("Please upload a .csv file.")
        if file.size > 50 * 1024 * 1024:
            raise forms.ValidationError("File too large (max 50MB).")
        return file
