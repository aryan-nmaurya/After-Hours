from django.urls import path

from apps.moderation.views import ReportCreateView

urlpatterns = [
    path("", ReportCreateView.as_view(), name="report-create"),
]
