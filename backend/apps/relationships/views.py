from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.relationships.models import PlayerRelationship
from apps.relationships.serializers import BulkRelationshipSerializer, PlayerRelationshipSerializer
from apps.relationships.services import upsert_relationships_bulk


class PlayerRelationshipViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Relationships are created and changed only through `bulk/`, which checks player ownership."""

    serializer_class = PlayerRelationshipSerializer

    def get_queryset(self):
        return PlayerRelationship.objects.filter(owner=self.request.user)

    @action(detail=False, methods=["post"], url_path="bulk")
    def bulk_upsert(self, request):
        serializer = BulkRelationshipSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            saved = upsert_relationships_bulk(
                request.user,
                serializer.validated_data["relationships"],
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except PermissionError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_403_FORBIDDEN)
        return Response(PlayerRelationshipSerializer(saved, many=True).data)
