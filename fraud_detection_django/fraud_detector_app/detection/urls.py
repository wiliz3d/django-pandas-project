from django.urls import path
from . import views

app_name = "detection"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("check/", views.manual_check, name="manual_check"),
    path("bulk-upload/", views.bulk_upload, name="bulk_upload"),
    path("bulk-results/download/<str:filename>/", views.download_bulk_results, name="download_bulk_results"),
    path("history/", views.history, name="history"),
]
