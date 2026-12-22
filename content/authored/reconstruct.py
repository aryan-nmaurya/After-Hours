"""Rebuild the card library in a staging area. Never writes to the live database.

    python content/authored/reconstruct.py backup    # verified copy of the live database
    python content/authored/reconstruct.py extract   # source JSON -> normalised, filtered candidates
    python content/authored/reconstruct.py pool      # blind judging batches: library + source + wave 6

The downloaded repository is data only; nothing in it is executed.
"""

from __future__ import annotations

from collections import Counter
from hashlib import sha256
import json
import random
import re
import sqlite3
import sys

import concepts
import stage5_checkpoint

REPO = stage5_checkpoint.ROOT.parent.parent
SOURCE = REPO / "content" / "external" / "party-game-sentences"
STAGING = REPO / "content" / "staging"
REPORTS = stage5_checkpoint.REPORTS
BATCH = 1000
ANCHORS = 40  # the same cards in every batch, to measure how strictly each judge scores

# Source-specific safety and playability filters, applied before the shared rules.
UNSAFE = re.compile(
    r"\b(wedgie|underwear|naked|strip|lick|slap|punch|kick|shave|alcohol|beer|wine|shot of|drunk|drugs?|"
    r"text messages?|your phone|call (someone|a|your)|prank call|social media|post (a|an|on)|selfie|"
    r"stranger|neighbou?r|in public|public place|outside|street|spoonful|raw (egg|onion)|hot sauce|mustard|"
    r"belly flop|swallow|sniff|smell|wax|pluck|tattoo|piercing|steal|stolen|arrested|shoplift|cheated on)\b",
    re.IGNORECASE,
)
ENDLESS = re.compile(r"\b(for the (next|rest of)|until your next turn|for an hour|all night)\b", re.IGNORECASE)
# Frames where only the noun changes: the first card of each frame is kept.
FRAMES = [
    r"most embarrassing thing you've (done|said)",
    r"accidentally walked into (a|the)",
    r"have the (power|ability) to control and manipulate",
    r"interpretive dance",
    r"speak in (a|an) .*(accent|voice)",
    r"let someone give you a makeover",
    r"put on a blindfold",
    r"stand on one (foot|leg)",
    r"sing .* backwards?",
]


def backup() -> None:
    STAGING.mkdir(parents=True, exist_ok=True)
    live = stage5_checkpoint.BACKEND / "db.sqlite3"
    target = stage5_checkpoint.BACKEND / "backups" / "db-before-reconstruction.sqlite3"
    target.parent.mkdir(exist_ok=True)
    source, copy = sqlite3.connect(f"file:{live.as_posix()}?mode=ro", uri=True), sqlite3.connect(target)
    with copy:
        source.backup(copy)
    tables = [r[0] for r in source.execute("select name from sqlite_master where type='table'")]
    counts = {t: (source.execute(f'select count(*) from "{t}"').fetchone()[0],
                  copy.execute(f'select count(*) from "{t}"').fetchone()[0]) for t in tables}
    result = {
        "backup": str(target.relative_to(REPO)),
        "integrity": copy.execute("pragma integrity_check").fetchone()[0],
        "foreign_key_violations": len(copy.execute("pragma foreign_key_check").fetchall()),
        "tables": len(tables),
        "row_count_mismatches": [t for t, (a, b) in counts.items() if a != b],
        "question_templates": counts["content_questiontemplate"][1],
        "sha256": sha256(target.read_bytes()).hexdigest(),
    }
    source.close()
    copy.close()
    stage5_checkpoint.write_json(STAGING / "backup_verification.json", result)
    print(json.dumps(result, indent=1))


def normalise() -> list[dict]:
    raw = SOURCE / "raw"
    nhie = json.loads((raw / "never-have-i-ever.json").read_text(encoding="utf-8"))
    tod = json.loads((raw / "truth-or-dare.json").read_text(encoding="utf-8"))
    wyr = json.loads((raw / "would-you-rather.json").read_text(encoding="utf-8"))

    def clean(text: str) -> str:
        return " ".join(str(text).split())

    def sentence(text: str, end: str) -> str:
        text = clean(text).rstrip(".?! ")
        return text[:1].upper() + text[1:] + end

    cards = []
    for i, item in enumerate(nhie):
        cards.append({"source_id": f"nhie:{i}", "game_id": "never_have_i_ever", "prompt_kind": "statement",
                      "text": "Never have I ever " + clean(item).rstrip(".") + ".", "options": []})
    for kind in ("truth", "dare"):
        for i, item in enumerate(tod[kind]):
            cards.append({"source_id": f"{kind}:{i}", "game_id": "truth_or_dare", "prompt_kind": kind,
                          "text": sentence(item, "?" if kind == "truth" else "."), "options": []})
    for i, parts in enumerate(wyr):
        if len(parts) != 2:
            cards.append({"source_id": f"wyr:{i}", "game_id": "would_you_rather", "prompt_kind": "dilemma",
                          "text": " / ".join(clean(x) for x in parts), "options": [], "rejected": "malformed entry"})
            continue
        a, b = parts
        options = [clean(x)[:1].upper() + clean(x)[1:] for x in (a, b)]
        cards.append({"source_id": f"wyr:{i}", "game_id": "would_you_rather", "prompt_kind": "dilemma",
                      "text": f"Would you rather {clean(a)} or {clean(b)}?", "options": options})
    return cards


def extract() -> None:
    stage5_checkpoint.setup_django()
    from apps.content.readability import reading_report
    from apps.content.validators import asks_for_private_phone_content, compute_canonical_hash, screen_template_content

    cards = normalise()
    library = concepts.library_cards()
    hashes = {compute_canonical_hash(c["game"], c["text"]) for c in library}
    seen: set = set()
    frames: set = set()
    kept = []
    for card in cards:
        if "rejected" in card:
            continue
        text, game = card["text"], card["game_id"]
        frame = next((f for f in FRAMES if re.search(f, text, re.IGNORECASE)), None)
        everything = " ".join([text, *card["options"]])
        digest = compute_canonical_hash(game, text)
        safety = screen_template_content(text, maturity_bucket="teen", mood_tags=["funny"], game_id=game,
                                         prompt_kind=card["prompt_kind"], options=card["options"])
        if UNSAFE.search(everything) or asks_for_private_phone_content(text, card["options"]) or not safety.passed:
            card["rejected"] = "unsafe or inappropriate"
        elif ENDLESS.search(everything):
            card["rejected"] = "unsupported format: effect lasts beyond the turn"
        elif digest in hashes:
            card["rejected"] = "exact duplicate of a library card"
        elif digest in seen:
            card["rejected"] = "exact duplicate within the source"
        elif frame and frame in frames:
            card["rejected"] = "same template with another noun"
        elif reading_report(text, card["options"]).level == "rewrite":
            card["rejected"] = "too long or too hard to read"
        else:
            if frame:
                frames.add(frame)
            seen.add(digest)
            kept.append(card)
    # Reworded duplicates inside the source itself.
    echoes = {h["key"] for h in concepts.collisions(
        [{"key": c["source_id"], "game": c["game_id"], "text": c["text"]} for c in kept], [])
        if h["score"] >= 0.55}
    for card in kept:
        if card["source_id"] in echoes:
            card["rejected"] = "reworded duplicate within the source"
    STAGING.mkdir(parents=True, exist_ok=True)
    (STAGING / "source_candidates.jsonl").write_text(
        "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cards), encoding="utf-8")
    reasons = Counter(c.get("rejected", "passed to judging") for c in cards)
    trivia = sum(len(json.loads(p.read_text(encoding="utf-8"))) for p in (SOURCE / "raw" / "trivia").glob("*.json"))
    summary = {"retrieved_party_sentences": len(cards), "trivia_excluded": trivia,
               "by_game": dict(Counter(f'{c["game_id"]}/{c["prompt_kind"]}' for c in cards)),
               "outcome": dict(reasons.most_common())}
    stage5_checkpoint.write_json(STAGING / "source_extraction.json", summary)
    print(json.dumps(summary, indent=1))


def judged_repeats() -> set[str]:
    keys = json.loads((REPORTS / "repetition_pairs_keys.json").read_text(encoding="utf-8"))
    return {keys[line.split("|")[0]] for line in (REPORTS / "repetition_verdicts.txt").read_text(
        encoding="utf-8").splitlines() if line.strip().endswith("|D") and line.split("|")[0] in keys}


def pool() -> None:
    stage5_checkpoint.setup_django()
    from apps.content.readability import reading_report
    from apps.content.validators import game_shape_problem

    repeats = judged_repeats()
    items, automatic = [], {}
    db = sqlite3.connect(f"file:{(stage5_checkpoint.BACKEND / 'db.sqlite3').as_posix()}?mode=ro", uri=True)
    rows = db.execute(
        "select t.canonical_key, t.game_id, l.prompt_text, l.options_localized from content_questiontemplate t "
        "join content_questionlocalization l on l.template_id = t.id where l.locale = 'en' and l.is_archived = 0 "
        "and t.review_status != 'rejected' and t.is_synthetic = 0 order by t.canonical_key").fetchall()
    db.close()
    for key, game, text, raw in rows:
        options = json.loads(raw or "[]")
        if key in repeats:
            automatic[key] = "repeat of an earlier card (judged)"
        elif game_shape_problem(game, text, options):
            automatic[key] = "does not follow its game"
        elif reading_report(text, options).level == "rewrite":
            automatic[key] = "too long or too hard to read"
        else:
            items.append({"ref": key, "origin": "library", "game": game, "text": text, "options": options})

    review = json.loads((REPORTS / "stage5_16000_editorial.json").read_text(encoding="utf-8"))
    dropped = set(review["rejected_keys"])
    wave6 = [json.loads(x) for p in sorted(stage5_checkpoint.SHARDS.glob("w06_*.jsonl"))
             for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
    for row in wave6:
        text, options = row["localizations"]["en"], row.get("options", {}).get("en", [])
        if (row["canonical_key"] not in dropped and reading_report(text, options).level != "rewrite"
                and not game_shape_problem(row["game_id"], text, options)):
            items.append({"ref": row["canonical_key"], "origin": "wave6", "game": row["game_id"], "text": text,
                          "options": options})
    for line in (STAGING / "source_candidates.jsonl").read_text(encoding="utf-8").splitlines():
        card = json.loads(line)
        if "rejected" not in card:
            items.append({"ref": card["source_id"], "origin": "source", "game": card["game_id"],
                          "text": card["text"], "options": card["options"]})

    # Sort so that the same game, setting and action sit together: a judge then sees look-alikes side by side.
    def order(item):
        setting, action, stems = concepts.signature(item["game"], item["text"])
        return (item["game"], setting, action, sorted(stems)[:3], item["ref"])

    items.sort(key=order)
    for number, item in enumerate(items, 1):
        item["id"] = f"P{number:05d}"
    anchors = random.Random(15000).sample(items, ANCHORS)
    anchor_ids = {a["id"] for a in anchors}

    def line(item):
        options = f' ({"; ".join(item["options"])})' if item["options"] else ""
        return f'{item["id"]} [{item["game"]}] {item["text"]}{options}'

    folder = STAGING / "judging"
    folder.mkdir(parents=True, exist_ok=True)
    body = [i for i in items if i["id"] not in anchor_ids]
    batches = [body[i:i + BATCH] for i in range(0, len(body), BATCH)]
    for number, batch in enumerate(batches, 1):
        (folder / f"batch_{number:02d}.txt").write_text(
            "\n".join(line(i) for i in [*anchors, *batch]) + "\n", encoding="utf-8")
    stage5_checkpoint.write_json(STAGING / "pool.json", {"items": items, "removed_before_judging": automatic,
                                                         "anchor_ids": sorted(anchor_ids), "batches": len(batches)})
    print(f"pool {len(items):,} cards in {len(batches)} batches; by origin {dict(Counter(i['origin'] for i in items))}")
    print("removed before judging:", dict(Counter(automatic.values())))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"backup": backup, "extract": extract, "pool": pool}[sys.argv[1]]()
