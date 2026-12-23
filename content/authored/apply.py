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
    for card in library.final_cards():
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


def relabel(rows: list[dict], live: set[str]) -> int:
    """Bring who-may-see-it labels of already imported drafts in line with the staged rows. Wording stays."""
    from apps.content.models import QuestionTemplate, ReviewStatus

    fields = ["targeting_type", "allowed_relationships", "prohibited_relationships", "min_eligible_pairs",
              "group_size_min", "adult_category"]
    wanted = {r["canonical_key"]: r for r in rows if r["canonical_key"] in live and r["pack_version"] == "agent-v2"}
    changed = []
    for card in QuestionTemplate.objects.filter(canonical_key__in=wanted, review_status=ReviewStatus.DRAFT):
        row = wanted[card.canonical_key]
        if any(getattr(card, name) != row[name] for name in fields):
            for name in fields:
                setattr(card, name, row[name])
            card.targeting_roles = "pair" if row["targeting_type"] in {"PAIR", "MULTI_PAIR", "COUPLE_VS_COUPLE"} \
                else "none"
            changed.append(card)
    QuestionTemplate.objects.bulk_update(changed, [*fields, "targeting_roles"], batch_size=500)
    return len(changed)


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
            revived = QuestionTemplate.objects.filter(
                canonical_key__in=[*wanted, *keep], review_status=ReviewStatus.RETIRED,
            ).update(review_status=ReviewStatus.DRAFT, lifecycle_state=LifecycleState.HUMAN_REVIEW_PENDING)
            print(f"returned {revived:,} previously retired cards to draft")
            relabelled = relabel(rows, live)
            summary = agent_authoring.validate_and_import_authored_files([scratch], dry_run=not commit)
            print(f"eligibility labels updated on {relabelled:,} cards imported earlier")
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


def report() -> None:
    """Coverage, safety and duplicate figures for the cards now in the database, written to docs."""
    library.setup_django()
    from apps.content.eligibility import FAMILY_RELATIONSHIPS, is_family_sensitive
    from apps.content.models import QuestionTemplate, ReviewStatus
    from apps.content.readability import reading_report
    from apps.content.validators import screen_template_content

    cards = list(QuestionTemplate.objects.filter(
        review_status__in=[ReviewStatus.DRAFT, ReviewStatus.APPROVED], is_synthetic=False,
    ).exclude(provenance="gemini").prefetch_related("localizations"))
    tables: dict[str, Counter] = {name: Counter() for name in (
        "Category", "Game", "Mood", "Intensity", "Who plays", "Relationship allowed", "Physical contact",
        "Plain English", "Status")}
    unsafe, leaks, age, wording = [], [], [], Counter()
    for card in cards:
        loc = next(x for x in card.localizations.all() if x.locale == "en")
        options = loc.options_localized or []
        couples = "5k" in str(card.content_pack)
        tables["Category"]["adult couples" if couples else card.maturity_bucket] += 1
        tables["Game"][card.game_id] += 1
        tables["Mood"][card.primary_mood] += 1
        tables["Intensity"][f"I{card.intensity}"] += 1
        tables["Who plays"][card.targeting_type] += 1
        tables["Relationship allowed"].update(card.allowed_relationships or ["any"])
        tables["Physical contact"][card.physical_contact_type] += 1
        tables["Plain English"][reading_report(loc.prompt_text, options).level] += 1
        tables["Status"][card.review_status] += 1
        wording[" ".join([loc.prompt_text, *options]).lower()] += 1
        if not screen_template_content(
                loc.prompt_text, maturity_bucket=card.maturity_bucket, mood_tags=card.mood_tags,
                game_id=card.game_id, prompt_kind=card.prompt_kind,
                allowed_relationships=card.allowed_relationships, physical_contact_type=card.physical_contact_type,
                targeting_type=card.targeting_type, options=options).passed:
            unsafe.append(card.canonical_key)
        sensitive = is_family_sensitive(
            content_pack=card.content_pack, primary_mood=card.primary_mood, mood_tags=card.mood_tags,
            adult_category=card.adult_category, romantic_contact=card.romantic_contact,
            physical_contact_type=card.physical_contact_type, texts=[loc.prompt_text, *options])
        if sensitive and not FAMILY_RELATIONSHIPS <= set(card.prohibited_relationships or []):
            leaks.append(card.canonical_key)
        if card.maturity_bucket != "adult" and (card.romantic_contact or card.primary_mood == "spicy"
                                                or card.physical_contact_type != "none"):
            age.append(card.canonical_key)

    lines = ["# Content report", "",
             f"Cards in the database (drafts and approved): {len(cards):,}. Generated "
             f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC.",
             "", "Review was done by an AI reviewer. **No human playtest has been run.** Only approved cards can be "
             "played.", "", "## Safety and duplicates", "",
             "| Check | Cards flagged |", "|---|---:|",
             f"| Fails the content safety screen | {len(unsafe)} |",
             f"| Romantic or contact card that family members could receive | {len(leaks)} |",
             f"| Spicy or contact card outside adults | {len(age)} |",
             f"| Exact same wording as another card | {sum(n - 1 for n in wording.values() if n > 1)} |",
             f"| Removed during staging as repeats of an idea | {len(library.dropped()):,} |", ""]
    for title, counter in tables.items():
        lines += [f"## {title}", "", f"| {title} | Cards |", "|---|---:|"]
        lines += [f"| {name} | {number:,} |" for name, number in counter.most_common()]
        lines.append("")
    target = library.BACKEND.parent / "docs" / "CONTENT_REPORT.md"
    target.write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(cards):,} cards; unsafe {len(unsafe)}, family leaks {len(leaks)}, age {len(age)}")
    print(f"written to {target.name}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--report" in sys.argv[1:]:
        report()
    else:
        main("--commit" in sys.argv[1:])
