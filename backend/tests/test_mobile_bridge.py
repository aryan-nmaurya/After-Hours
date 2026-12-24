"""The Android app's in-process engine: content packaging, one local owner, and a round of play."""

import os
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent

# Runs in its own process, as on the phone: mobile.start() picks its own settings and database.
SCRIPT = r"""
import json, sys
# Not installed on the phone. Importing any of them must fail here as it would there.
for absent in ("drf_spectacular", "daphne", "pydantic", "redis", "channels_redis", "psycopg", "yaml"):
    sys.modules[absent] = None
from afterhours import mobile

mobile.start(sys.argv[1], sys.argv[2])

def call(method, path, body=None):
    reply = json.loads(mobile.request(method, "/api/v1" + path, json.dumps(body) if body is not None else ""))
    try:
        return reply["status"], json.loads(reply["body"])
    except ValueError:
        return reply["status"], None

assert call("GET", "/auth/me/")[0] == 200
ids = [call("POST", "/players/", {"display_name": n, "age": 25, "adult_verified": True})[1]["id"] for n in "ABC"]
assert len(call("GET", "/players/")[1]) == 3, "every call must reach the same workspace"
status, draft = call("POST", "/sessions/", {"player_ids": ids, "selected_games": ["never_have_i_ever"]})
assert status == 201, draft
session = call("POST", f"/sessions/{draft['id']}/start/")[1]
assert session["current_round"]["rendered_payload"]["prompt_text"]
status, session = call("POST", f"/sessions/{draft['id']}/skip/", {"expected_revision": session["state_revision"]})
assert status == 200 and session["current_round_number"] == 2
assert call("GET", "/history/")[1]
for online_only in ("/rooms/", "/admin/metrics/"):
    assert call("GET", online_only)[0] == 404
print("ok")
"""


def test_the_app_engine_plays_from_a_packaged_database(tmp_path):
    source = tmp_path / "source.sqlite3"
    content = tmp_path / "content.sqlite3"
    env = {**os.environ, "DATABASE_URL": f"sqlite:///{source.as_posix()}"}
    for command in (["migrate", "-v0"], ["seed_pilot_content"]):
        subprocess.run([sys.executable, "manage.py", *command], cwd=BACKEND, env=env, check=True, capture_output=True)

    sys.path.insert(0, str(BACKEND / "scripts"))
    from build_mobile_content import build

    assert build(source, content) > 0

    result = subprocess.run(
        [sys.executable, "-c", SCRIPT, str(tmp_path / "phone"), str(content)],
        cwd=BACKEND,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr[-3000:]
    assert result.stdout.strip().endswith("ok")
