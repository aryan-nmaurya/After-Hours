"""Export the library in the database to Excel. Read-only.

    python content/authored/export.py     # system Python with openpyxl

Run `apply.py --commit` first. Writes content/exports/after_hours_library.xlsx.
"""

from __future__ import annotations

from collections import Counter
import json
import sqlite3

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

import concepts
import library

EXPORT = library.STAGING.parent / "exports" / "after_hours_library.xlsx"
HEADER = ["#", "Age group", "Pack", "Game", "Mood", "Intensity", "Who plays", "Relationships", "Question",
          "Options", "Origin", "Review", "Card ID"]
SOURCE_URL = "https://github.com/itsbrunodev/party-game-sentences"
ORIGIN = {"library": "Existing library (kept)", "curated": "Hand curated", "new": "Written for this rebuild (Claude)"}


def library_cards() -> list[dict]:
    """The library as it stands in the database: every draft and approved card."""
    db = sqlite3.connect(f"file:{concepts.DB.as_posix()}?mode=ro", uri=True)
    rows = db.execute(
        "select t.canonical_key, t.maturity_bucket, t.content_pack, t.primary_mood, t.intensity, t.targeting_type, "
        "t.allowed_relationships, t.game_id, l.prompt_text, l.options_localized, t.provenance, t.review_status "
        "from content_questiontemplate t join content_questionlocalization l on l.template_id = t.id "
        "where t.review_status in ('draft', 'approved') and t.provenance != 'gemini' and t.is_synthetic = 0 "
        "and l.locale = 'en' and l.is_archived = 0 order by t.maturity_bucket, t.game_id, t.canonical_key").fetchall()
    db.close()
    keys = ("key", "bucket", "pack", "mood", "intensity", "targeting", "relationships", "game", "text", "options",
            "origin", "review")
    cards = [dict(zip(keys, row, strict=True)) for row in rows]
    for card in cards:
        card["relationships"] = json.loads(card["relationships"] or "[]")
        card["options"] = json.loads(card["options"] or "[]")
        if card["origin"] != "curated":
            card["origin"] = "new" if card["key"].startswith("ag6_") else "library"
        card["review"] = "approved" if card["review"] == "approved" else "kept by AI reviewer, not yet approved"
    return cards


def sheet(book: Workbook, title: str, header: list[str], rows: list[list], widths: list[int]) -> None:
    ws = book.create_sheet(title)
    ws.append(header)
    for row in rows:
        ws.append(row)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for index, width in enumerate(widths):
        ws.column_dimensions[chr(65 + index)].width = width
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def pack_group(card: dict) -> str:
    return "rel" if "5k" in str(card["pack"]) else card["bucket"]


def main() -> None:
    cards = library_cards()
    book = Workbook()
    about = book.active
    about.title = "About"
    counts = Counter(pack_group(c) for c in cards)
    for line in [
        "After Hours - question library",
        f"Cards in this file: {len(cards):,} of a 15,000 target.",
        "Status: see the Review column. Only approved cards can be played.",
        "Review: an AI reviewer kept these cards. No human playtest has been run.",
        f"Source: {SOURCE_URL} (MIT) was evaluated; none of its cards are in this file (see Sources).",
    ]:
        about.append([line])
    about.column_dimensions["A"].width = 110
    for cell in about["A"]:
        cell.alignment = Alignment(wrap_text=True)

    rows = [[n, c["bucket"], c["pack"], c["game"], c["mood"], c["intensity"], c["targeting"],
             ", ".join(c["relationships"]), c["text"], "; ".join(c["options"]), ORIGIN[c["origin"]], c["review"],
             c["key"]] for n, c in enumerate(cards, 1)]
    sheet(book, "Questions", HEADER, rows, [7, 11, 14, 22, 13, 9, 17, 24, 90, 40, 34, 20, 24])
    names = {"normal": "Normal", "teen": "Teenagers", "adult": "Adult 18+", "rel": "Adult relationships"}
    sheet(book, "Coverage", ["Category", "Cards", "Target", "Still needed"],
          [[names[k], counts.get(k, 0), v, max(v - counts.get(k, 0), 0)] for k, v in library.BUCKETS.items()],
          [24, 10, 10, 14])
    for title, field in (("Games", "game"), ("Moods", "mood")):
        sheet(book, title, [title[:-1], "Cards"], sorted(map(list, Counter(c[field] for c in cards).items())),
              [28, 10])
    source = library.STAGING.parent / "external" / "party-game-sentences"
    sources = [[SOURCE_URL], [f"Pinned commit {(source / 'PINNED_COMMIT').read_text(encoding='utf-8').strip()}"], [""]]
    sources += [[line] for line in (source / "raw" / "LICENSE").read_text(encoding="utf-8").splitlines()]
    sheet(book, "Sources", ["Source and licence"], sources, [110])
    EXPORT.parent.mkdir(exist_ok=True)
    book.save(EXPORT)
    print(f"{len(cards):,} cards written to {EXPORT}")
    print({k: counts.get(k, 0) for k in [*library.BUCKETS, "unassigned"]})


if __name__ == "__main__":
    main()
