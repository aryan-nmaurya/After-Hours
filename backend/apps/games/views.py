from django.db.models import Count
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.content.models import QuestionTemplate, ReviewStatus
from apps.games.registry import list_game_definitions


class GameLibraryListView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        counts_qs = (
            QuestionTemplate.objects.filter(review_status=ReviewStatus.APPROVED, is_synthetic=False)
            .values("game_id", "maturity_bucket")
            .annotate(total=Count("*"))  # "*" lets idx_library_counts answer without reading rows
        )
        counts_map: dict[str, dict[str, int]] = {}
        for row in counts_qs:
            counts_map.setdefault(row["game_id"], {"normal": 0, "teen": 0, "adult": 0})
            counts_map[row["game_id"]][row["maturity_bucket"]] = row["total"]

        games = []
        for item in list_game_definitions():
            item["approved_counts"] = counts_map.get(
                item["slug"], {"normal": 0, "teen": 0, "adult": 0}
            )
            games.append(item)
        return Response(games)
