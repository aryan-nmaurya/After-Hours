from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.players.views import PlayerProfileViewSet

router = DefaultRouter()
router.register("", PlayerProfileViewSet, basename="player")

urlpatterns = [
    path("", include(router.urls)),
]
