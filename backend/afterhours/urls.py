from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from afterhours import openapi  # noqa: F401  (registers the auth scheme for the API docs)
from afterhours.health import health_view
from apps.intelligence.views import PlaytestFeedbackView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/v1/health/", health_view, name="health"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/players/", include("apps.players.urls")),
    path("api/v1/relationships/", include("apps.relationships.urls")),
    path("api/v1/groups/", include("apps.groups.urls")),
    path("api/v1/games/", include("apps.games.urls")),
    path("api/v1/sessions/", include("apps.game_sessions.urls")),
    path("api/v1/history/", include("apps.history.urls")),
    path("api/v1/rooms/", include("apps.multiplayer.urls")),
    path("api/v1/reports/", include("apps.moderation.urls")),
    path("api/v1/playtesting/feedback/", PlaytestFeedbackView.as_view(), name="playtest-feedback"),
    path("api/v1/admin/", include("apps.intelligence.urls")),
]
