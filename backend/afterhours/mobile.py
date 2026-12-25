"""Bridge the Android app calls: start() once, then request() for every API call.

Django runs in-process. There is no socket, port or server, so nothing else on the phone can reach it.
"""

import io
import json
import os
import secrets
import shutil
import sqlite3
import sys
from pathlib import Path

_application = None


def refresh_cards(database_path: Path, content_db_path: Path) -> int:
    """Update question wording/options from a newer bundled content.sqlite3 without touching user data.

    Matches cards by canonical_key so existing template UUIDs (and history/exposure foreign keys)
    stay 100% intact. Safe and idempotent to call on upgrades.
    """
    con = sqlite3.connect(database_path)
    try:
        cur = con.cursor()
        cur.execute("ATTACH DATABASE ? AS src", (str(content_db_path),))
        cur.execute("BEGIN IMMEDIATE")
        cur.execute(
            """
            UPDATE content_questionlocalization
            SET
                prompt_text = (
                    SELECT sl.prompt_text
                    FROM src.content_questiontemplate st
                    JOIN src.content_questionlocalization sl ON sl.template_id = st.id
                    JOIN content_questiontemplate dt ON dt.canonical_key = st.canonical_key
                    WHERE dt.id = content_questionlocalization.template_id
                      AND sl.locale = content_questionlocalization.locale
                      AND sl.is_archived = 0
                    LIMIT 1
                ),
                secondary_text = (
                    SELECT sl.secondary_text
                    FROM src.content_questiontemplate st
                    JOIN src.content_questionlocalization sl ON sl.template_id = st.id
                    JOIN content_questiontemplate dt ON dt.canonical_key = st.canonical_key
                    WHERE dt.id = content_questionlocalization.template_id
                      AND sl.locale = content_questionlocalization.locale
                      AND sl.is_archived = 0
                    LIMIT 1
                ),
                options_localized = (
                    SELECT sl.options_localized
                    FROM src.content_questiontemplate st
                    JOIN src.content_questionlocalization sl ON sl.template_id = st.id
                    JOIN content_questiontemplate dt ON dt.canonical_key = st.canonical_key
                    WHERE dt.id = content_questionlocalization.template_id
                      AND sl.locale = content_questionlocalization.locale
                      AND sl.is_archived = 0
                    LIMIT 1
                )
            WHERE is_archived = 0
              AND EXISTS (
                  SELECT 1
                  FROM src.content_questiontemplate st
                  JOIN src.content_questionlocalization sl ON sl.template_id = st.id
                  JOIN content_questiontemplate dt ON dt.canonical_key = st.canonical_key
                  WHERE dt.id = content_questionlocalization.template_id
                    AND sl.locale = content_questionlocalization.locale
                    AND sl.is_archived = 0
                    AND (
                        sl.prompt_text != content_questionlocalization.prompt_text
                        OR sl.secondary_text != content_questionlocalization.secondary_text
                        OR sl.options_localized != content_questionlocalization.options_localized
                    )
              )
            """
        )
        updated = cur.rowcount if cur.rowcount and cur.rowcount > 0 else 0
        con.commit()
        return updated
    except Exception:
        con.rollback()
        raise
    finally:
        try:
            con.execute("DETACH DATABASE src")
        except sqlite3.Error:
            pass
        con.close()


def start(files_dir: str, content_db: str, content_version: str = "") -> None:
    """Prepare the private database (seeded on first launch, refreshed on app upgrade) and load Django."""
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
    version_file = home / "content.version"
    installed_version = version_file.read_text(encoding="utf-8").strip() if version_file.exists() else ""

    if not database.exists():
        partial = home / "afterhours.sqlite3.partial"
        shutil.copyfile(content_db, partial)
        partial.replace(database)  # an interrupted first launch must not leave half a database
        if content_version:
            version_file.write_text(content_version, encoding="utf-8")
    elif content_db and Path(content_db).exists() and content_version and installed_version != content_version:
        refresh_cards(database, Path(content_db))
        version_file.write_text(content_version, encoding="utf-8")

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
