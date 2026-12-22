from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.game_sessions.views import GameSessionViewSet

router = DefaultRouter()
router.register("", GameSessionViewSet, basename="game-session")

urlpatterns = [
    path("", include(router.urls)),
]
