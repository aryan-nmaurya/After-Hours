"""Bridge the Android app calls: start() once, then request() for every API call.

Django runs in-process. There is no socket, port or server, so nothing else on the phone can reach it.
"""

import io
import json
import os
import secrets
import shutil
import sys
from pathlib import Path

_application = None


def start(files_dir: str, content_db: str) -> None:
    """Prepare the private database (seeded from the packaged cards on first launch) and load Django."""
    global _application
    if _application is not None:
        return
    home = Path(files_dir)
    home.mkdir(parents=True, exist_ok=True)

    # Generated on the device, so no secret ships inside the APK.
    key_file = home / "secret.key"
    if not key_file.exists():
        key_file.write_text(secrets.token_urlsafe(50), encoding="utf-8")

    database = home / "afterhours.sqlite3"
    if not database.exists():
        partial = home / "afterhours.sqlite3.partial"
        shutil.copyfile(content_db, partial)
        partial.replace(database)  # an interrupted first launch must not leave half a database

    os.environ["SECRET_KEY"] = key_file.read_text(encoding="utf-8")
    os.environ["DATABASE_URL"] = f"sqlite:///{database.as_posix()}"
    os.environ["DEBUG"] = "false"
    os.environ["DJANGO_SETTINGS_MODULE"] = "afterhours.mobile_settings"

    import django

    django.setup()
    from django.core.handlers.wsgi import WSGIHandler
    from django.core.management import call_command

    call_command("migrate", verbosity=0, interactive=False)  # schema changes from an app update
    _application = WSGIHandler()


def request(method: str, target: str, body: str = "") -> str:
    """Run one API call. Returns JSON: {"status": int, "body": str}."""
    path, _, query = target.partition("?")
    data = body.encode("utf-8")
    status: list[int] = []
    response = _application(
        {
            "REQUEST_METHOD": method,
            "PATH_INFO": path,
            "QUERY_STRING": query,
            "SERVER_NAME": "device",
            "SERVER_PORT": "80",
            "HTTP_HOST": "device",
            "CONTENT_TYPE": "application/json",
            "CONTENT_LENGTH": str(len(data)),
            "wsgi.input": io.BytesIO(data),
            "wsgi.errors": sys.stderr,
            "wsgi.url_scheme": "http",
        },
        lambda line, headers: status.append(int(line.split()[0])),
    )
    try:
        content = b"".join(response)
    finally:
        response.close()
    return json.dumps({"status": status[0], "body": content.decode("utf-8")})


def lan_sanitize(snapshot_json: str, viewer_player_id: str = "", is_host: bool = False) -> str:
    """Strip unrevealed private answers/votes before broadcasting a snapshot to a phone."""
    from apps.multiplayer.lan_filter import sanitize_snapshot_for_viewer

    data = json.loads(snapshot_json)
    safe = sanitize_snapshot_for_viewer(data, viewer_player_id or None, is_host=bool(is_host))
    return json.dumps(safe)
