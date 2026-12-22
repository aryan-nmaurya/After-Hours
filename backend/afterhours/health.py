from django.core.cache import cache
from django.db import connection
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@permission_classes([AllowAny])
def health_view(request):
    db_ok = False
    cache_ok = False
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            db_ok = True
    except Exception:
        db_ok = False

    try:
        cache.set("ah_health_ping", "1", timeout=5)
        cache_ok = cache.get("ah_health_ping") == "1"
    except Exception:
        cache_ok = False

    status_code = 200 if (db_ok and cache_ok) else 503
    return Response(
        {
            "status": "ok" if status_code == 200 else "degraded",
            "service": "after-hours-api",
            "database": db_ok,
            "cache": cache_ok,
        },
        status=status_code,
    )
