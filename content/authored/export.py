"""Export the staged library (retained + reviewer-kept new cards) to Excel. Read-only on the database.

    python content/authored/export.py     # system Python with openpyxl

Run `library.py build` first. Writes content/exports/after_hours_library_staged.xlsx.
"""

from __future__ import annotations

from collections import Counter
import json
import sqlite3

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

import concepts
import library

EXPORT = library.STAGING.parent / "exports" / "after_hours_library_staged.xlsx"
HEADER = ["#", "Age group", "Pack", "Game", "Mood", "Intensity", "Who plays", "Relationships", "Question",
          "Options", "Origin", "Review", "Card ID"]
SOURCE_URL = "https://github.com/itsbrunodev/party-game-sentences"
ORIGIN = {"library": "Existing library (kept)", "wave6": "Existing replacement draft",
          "source": "itsbrunodev/party-game-sentences (MIT)", "new": "Written for this rebuild (Claude)"}


def database_metadata() -> dict[str, dict]:
    db = sqlite3.connect(f"file:{concepts.DB.as_posix()}?mode=ro", uri=True)
    rows = db.execute(
        "select canonical_key, maturity_bucket, content_pack, primary_mood, intensity, targeting_type, "
        "allowed_relationships from content_questiontemplate").fetchall()
    db.close()
    return {r[0]: {"bucket": r[1], "pack": r[2], "mood": r[3], "intensity": r[4], "targeting": r[5],
                   "relationships": json.loads(r[6] or "[]")} for r in rows}


def staged() -> list[dict]:
    database = database_metadata()
    wave6 = {}
    for path in library.SHARDS.glob("w06_*.jsonl"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                wave6[row["canonical_key"]] = row
    cards = []
    for card in json.loads((library.OUT / "retained.json").read_text(encoding="utf-8")):
        meta = database.get(card["key"])
        if not meta and card["key"] in wave6:
            row = wave6[card["key"]]
            meta = {"bucket": row["maturity_bucket"], "pack": row.get("content_pack", "core_20k"),
                    "mood": row["primary_mood"], "intensity": row["intensity"], "targeting": row["targeting_type"],
                    "relationships": row.get("allowed_relationships", [])}
        # Source cards get their age group and mood before import.
        meta = meta or {"bucket": "unassigned", "pack": "", "mood": "", "intensity": "", "targeting": "",
                        "relationships": []}
        cards.append({**meta, "game": card["game"], "text": card["text"], "options": card["options"],
                      "origin": card["origin"], "key": card["key"], "review": "kept by model judge"})
    _, kept = library.reviewed()
    gone = library.dropped()
    cards = [c for c in cards if c["key"] not in gone]
    for row in library.new_rows():
        if library.fingerprint(row) in kept and library.fingerprint(row) not in gone:
            cards.append({"bucket": row["maturity_bucket"], "pack": row["content_pack"], "mood": row["primary_mood"],
                          "intensity": row["intensity"], "targeting": row["targeting_type"],
                          "relationships": row["allowed_relationships"], "game": row["game_id"],
                          "text": row["localizations"]["en"], "options": row["options"]["en"], "origin": "new",
                          "key": row["canonical_key"], "review": "kept by model judge"})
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
    cards = staged()
    book = Workbook()
    about = book.active
    about.title = "About"
    counts = Counter(pack_group(c) for c in cards)
    for line in [
        "After Hours - staged library export",
        f"Cards in this file: {len(cards):,} of a 15,000 target.",
        "Status: staged drafts. Nothing here is approved and the live database is unchanged.",
        "Review: a model judge kept these cards. No human playtest has been run.",
        f"Licence: cards marked MIT come from {SOURCE_URL}, Copyright (c) 2023 brunolepis (see Sources).",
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
    sheet(book, "Coverage", ["Category", "Staged", "Target", "Still needed"],
          [[names[k], counts.get(k, 0), v, max(v - counts.get(k, 0), 0)] for k, v in library.BUCKETS.items()],
          [24, 10, 10, 14])
    for title, field in (("Games", "game"), ("Moods", "mood")):
        sheet(book, title, [title[:-1], "Staged"], sorted(map(list, Counter(c[field] for c in cards).items())),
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
