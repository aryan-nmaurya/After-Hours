from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.relationships.views import PlayerRelationshipViewSet

router = DefaultRouter()
router.register("", PlayerRelationshipViewSet, basename="relationship")

urlpatterns = [
    path("", include(router.urls)),
]
