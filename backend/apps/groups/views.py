from rest_framework import viewsets

from apps.groups.models import SavedGroup
from apps.groups.serializers import SavedGroupSerializer


class SavedGroupViewSet(viewsets.ModelViewSet):
    serializer_class = SavedGroupSerializer

    def get_queryset(self):
        return (
            SavedGroup.objects.filter(owner=self.request.user, is_archived=False)
            .prefetch_related("memberships__player")
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
