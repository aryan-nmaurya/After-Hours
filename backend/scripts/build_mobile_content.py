"""Build the card database that ships inside the Android app.

usage: python scripts/build_mobile_content.py <source.sqlite3> <out.sqlite3>

The output is a freshly migrated database plus the approved cards and nothing else: no players,
sessions, accounts, reviews or keys from the source can end up in the APK.
"""

import os
import sqlite3
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
APPROVED = "review_status = 'approved' AND is_synthetic = 0"
EXPECTED_CARDS = 15_000


def build(source: Path, out: Path) -> int:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    subprocess.run(
        [sys.executable, "manage.py", "migrate", "-v0"],
        cwd=BACKEND,
        env={**os.environ, "DATABASE_URL": f"sqlite:///{out.resolve().as_posix()}"},
        check=True,
    )
    db = sqlite3.connect(out, uri=False)
    db.execute("ATTACH DATABASE ? AS source", (str(source.resolve()),))

    def copy(table: str, where: str) -> None:
        columns = ", ".join(f'"{row[1]}"' for row in db.execute(f"PRAGMA main.table_info({table})"))
        db.execute(f"INSERT OR REPLACE INTO main.{table} ({columns}) SELECT {columns} FROM source.{table} WHERE {where}")

    copy("games_gamedefinition", "1")
    copy("content_questiontemplate", APPROVED)
    copy(
        "content_questionlocalization",
        f"review_status = 'approved' AND template_id IN (SELECT id FROM source.content_questiontemplate WHERE {APPROVED})",
    )
    cards = db.execute("SELECT COUNT(*) FROM content_questiontemplate").fetchone()[0]
    db.commit()
    db.execute("DETACH DATABASE source")
    db.execute("ANALYZE")
    db.commit()
    db.execute("VACUUM")
    db.close()
    return cards


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    count = build(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f"{count} approved cards -> {sys.argv[2]} ({Path(sys.argv[2]).stat().st_size / 1e6:.1f} MB)")
    if count < EXPECTED_CARDS:
        sys.exit(f"Refusing: expected at least {EXPECTED_CARDS} approved cards.")
