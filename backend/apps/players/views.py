from rest_framework import viewsets

from apps.players.models import PlayerProfile
from apps.players.serializers import PlayerProfileSerializer


class PlayerProfileViewSet(viewsets.ModelViewSet):
    serializer_class = PlayerProfileSerializer

    def get_queryset(self):
        qs = PlayerProfile.objects.filter(owner=self.request.user)
        include_archived = self.request.query_params.get("include_archived") == "true"
        if not include_archived:
            qs = qs.filter(is_archived=False)
        return qs

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
