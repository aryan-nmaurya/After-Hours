from django.urls import path

from apps.multiplayer.views import (
    RoomActionView,
    RoomCreateView,
    RoomDetailView,
    RoomJoinView,
    RoomReadyView,
)

urlpatterns = [
    path("", RoomCreateView.as_view(), name="room-create"),
    path("join/", RoomJoinView.as_view(), name="room-join"),
    path("<str:code>/", RoomDetailView.as_view(), name="room-detail"),
    path("<str:code>/ready/", RoomReadyView.as_view(), name="room-ready"),
    path("<str:code>/actions/", RoomActionView.as_view(), name="room-actions"),
]
