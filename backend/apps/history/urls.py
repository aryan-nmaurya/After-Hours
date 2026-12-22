from django.urls import path

from apps.history.views import HistoryListView

urlpatterns = [
    path("", HistoryListView.as_view(), name="history-list"),
]
