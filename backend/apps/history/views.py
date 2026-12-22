from rest_framework.response import Response
from rest_framework.views import APIView

from apps.game_sessions.models import GameSession, SessionStatus


class HistoryListView(APIView):
    def get(self, request):
        sessions = (
            GameSession.objects.filter(owner=request.user)
            .exclude(status=SessionStatus.ABANDONED)
            .prefetch_related("players", "rounds")
            .order_by("-updated_at")[:50]
        )
        items = []
        for s in sessions:
            players = sorted(s.players.all(), key=lambda p: (-p.score, p.seat_order))
            rounds_summary = [
                {
                    "round_number": r.round_number,
                    "game_slug": r.game_slug,
                    "status": r.status,
                    "template_id": str(r.template_id) if r.template_id else None,
                }
                for r in s.rounds.all()
            ]
            items.append(
                {
                    "id": str(s.id),
                    "status": s.status,
                    "maturity_mode": s.maturity_mode,
                    "locale": s.locale,
                    "rotation_mode": s.rotation_mode,
                    "device_mode": s.device_mode,
                    "current_round_number": s.current_round_number,
                    "selected_games": (s.configuration or {}).get("selected_games", []),
                    "players": [
                        {"id": str(p.id), "display_name": p.display_name, "score": p.score}
                        for p in players
                    ],
                    "rounds": rounds_summary,
                    "started_at": s.started_at.isoformat() if s.started_at else None,
                    "completed_at": s.completed_at.isoformat() if s.completed_at else None,
                    "updated_at": s.updated_at.isoformat(),
                }
            )
        return Response(items)
