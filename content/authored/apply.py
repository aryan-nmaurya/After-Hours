"""Load the staged library into the database as drafts and retire the cards it replaces.

    python content/authored/apply.py             # dry run: validate and count, no writes
    python content/authored/apply.py --commit    # back up, retire, import

Nothing is approved or deleted. Run `library.py build` first. Repeat detection has already happened
in the staging review, so the importer's near-duplicate comparison is switched off here; its schema,
safety, family, age and exact-duplicate checks all stay on.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import json
import sqlite3
import sys

import library


def staged_rows() -> tuple[list[dict], set[str]]:
    """(new rows to import, keys of cards already in the database that stay)."""
    wave6 = {}
    for path in library.SHARDS.glob("w06_*.jsonl"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                wave6[row["canonical_key"]] = row
    rows, keep = [], set()
    for card in library.kept_cards():
        if "row" in card:
            rows.append(card["row"])
        elif card["old"]["origin"] == "library":
            keep.add(card["old"]["key"])
        elif card["old"]["key"] in wave6:
            rows.append(wave6[card["old"]["key"]])
    return rows, keep


def backup() -> None:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target = library.BACKEND / "backups" / f"db-before-library-{stamp}.sqlite3"
    target.parent.mkdir(exist_ok=True)
    source, copy = sqlite3.connect(library.BACKEND / "db.sqlite3"), sqlite3.connect(target)
    with copy:
        source.backup(copy)
    if copy.execute("pragma integrity_check").fetchone()[0] != "ok":
        raise SystemExit("backup failed its integrity check")
    source.close()
    copy.close()
    print(f"database backed up to {target.name}")


def main(commit: bool) -> None:
    rows, keep = staged_rows()
    scratch = library.OUT / "import.jsonl"
    scratch.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")

    library.setup_django()
    from django.db import connection, transaction
    from apps.content.models import LifecycleState, QuestionTemplate, ReviewStatus
    from apps.intelligence import agent_authoring

    def existing_without_retired():
        """Keys must stay unique across everything; wording only has to differ from cards still in use."""
        keys = set(QuestionTemplate.objects.values_list("canonical_key", flat=True))
        hashes = set(QuestionTemplate.objects.exclude(review_status=ReviewStatus.RETIRED)
                     .values_list("canonical_hash", flat=True))
        return keys, hashes, {"en": []}

    agent_authoring._load_existing_dedup_index = existing_without_retired
    agent_authoring.is_near_duplicate = lambda *_: False

    wanted = [r["canonical_key"] for r in rows]
    live = set(QuestionTemplate.objects.filter(canonical_key__in=wanted).values_list("canonical_key", flat=True))
    replaced = QuestionTemplate.objects.filter(
        provenance="agent", is_synthetic=False, review_status=ReviewStatus.DRAFT,
    ).exclude(canonical_key__in=keep).exclude(canonical_key__in=wanted)
    print(f"staged: {len(keep):,} cards already in the database, {len(rows):,} to import "
          f"({len(live):,} already there); {replaced.count():,} drafts to retire")

    class Undo(Exception):
        pass

    try:
        if commit:
            backup()
        with transaction.atomic():
            retired = replaced.update(review_status=ReviewStatus.RETIRED, lifecycle_state=LifecycleState.RETIRED)
            summary = agent_authoring.validate_and_import_authored_files([scratch], dry_run=not commit)
            failures = [f for f in summary["failures"] if f.get("key") not in live]
            for failure in failures[:15]:
                print(" ", failure.get("key"), failure["kind"], str(failure["reasons"])[:120])
            print(f"retired {retired:,}; valid {summary['valid_ready_or_imported']:,}; rejected {len(failures):,}")
            if not commit:
                raise Undo
    except Undo:
        print("dry run: nothing changed")
        return

    drafts = QuestionTemplate.objects.filter(provenance="agent", is_synthetic=False, review_status=ReviewStatus.DRAFT)
    print("drafts now:", dict(Counter(f"{p}:{b}" for p, b in drafts.values_list("content_pack", "maturity_bucket"))))
    print("approved (unchanged):", QuestionTemplate.objects.filter(review_status=ReviewStatus.APPROVED).count())
    with connection.cursor() as cursor:
        print("integrity:", cursor.execute("pragma integrity_check").fetchone()[0],
              "| foreign key violations:", len(cursor.execute("pragma foreign_key_check").fetchall()))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main("--commit" in sys.argv[1:])
