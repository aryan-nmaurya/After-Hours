from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.groups.views import SavedGroupViewSet

router = DefaultRouter()
router.register("", SavedGroupViewSet, basename="group")

urlpatterns = [
    path("", include(router.urls)),
]
