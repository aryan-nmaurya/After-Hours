from django.urls import path

from apps.games.views import GameLibraryListView

urlpatterns = [
    path("", GameLibraryListView.as_view(), name="game-library"),
]
