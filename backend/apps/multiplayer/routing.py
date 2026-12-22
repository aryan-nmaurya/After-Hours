from django.urls import re_path

from apps.multiplayer.consumers import RoomConsumer

websocket_urlpatterns = [
    re_path(r"^ws/rooms/(?P<code>[A-Za-z0-9]+)/$", RoomConsumer.as_asgi()),
]
