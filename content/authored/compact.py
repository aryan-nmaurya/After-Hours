"""Compact authoring and review: one line per card in and out.

Authors write only `n|text|option;option`. Metadata comes from the assigned slot,
so no text is generated here. Reads the database read-only; never imports.

    python content/authored/compact.py rewrite RUN KEYS.json   # packs asking authors to replace weak cards
    python content/authored/compact.py check RUN a             # expand, validate, find collisions
    python content/authored/compact.py dump FILE.jsonl [start] [count]
    python content/authored/compact.py patch FILE.jsonl PATCH.txt    # lines: key-number|text|opt;opt
"""

from __future__ import annotations

import json
from pathlib import Path
import random
import re
import sys

import concepts

ROOT = Path(__file__).resolve().parent
AUTHORS = "abc"
ALLOCATION = {"core_20k:normal": 32, "core_20k:teen": 64, "core_20k:adult": 64, "adult_relationship_5k:adult": 40}


def alloc(row: dict) -> str:
    return f'{row.get("content_pack", "core_20k")}:{row["maturity_bucket"]}'


def slot_line(number: int, row: dict) -> str:
    """Only what the card must be. No setting, twist or wording is imposed."""
    text = row["localizations"]["en"]
    names = " ".join(dict.fromkeys(re.findall(r"\{[a-z0-9_]+\}", text)))
    flags = []
    if row.get("options", {}).get("en"):
        flags.append(f'{len(row["options"]["en"])} options')
    if row.get("timer_hint_seconds"):
        flags.append(f'{row["timer_hint_seconds"]}s timer')
    if row.get("physical_contact_type", "none") != "none":
        flags.append(f'contact={row["physical_contact_type"]} (say optional)')
    pack = " couples" if row.get("content_pack") == "adult_relationship_5k" else ""
    rel = [r for r in row.get("allowed_relationships", []) if r != "any"]
    bits = [f"{number}", row["game_id"] + ("/" + row["prompt_kind"] if row["game_id"] == "truth_or_dare" else ""),
            row["maturity_bucket"] + pack, row["targeting_type"], f'{row["primary_mood"]} {row["intensity"]}',
            ",".join(rel), names, ", ".join(flags)]
    old = " | ".join(b for b in bits if b)
    return f'{old}\n   weak card: {text}'


PACK_HEADER = """# Rewrite pack {author} ({count} cards)
Each card below was judged weak. Write one better card for the same slot to `{out}` as
`n|card text|option;option` (options only where the slot says so).
- Keep the game, age group, mood and who plays. Change the idea when the idea is the problem; keep the
  core and sharpen it when only the wording is.
- Aim for a real laugh or a surprise: something people do or choose at the table, with room for a comeback
  and a different result with a different group. Short spoken English. Plain is better than decorated.
- Plain spoken English for second-language players: understood on first hearing, about 15 words or fewer plus
  names, everyday words, one idea. Plain must not mean bland: keep the surprise and the thing people do.
- Do not add a setting, character or twist that the question does not need.
- Game shapes: most_likely_to "Who is most likely to..."; never_have_i_ever "Never have I ever...";
  five_second_rule "name 3 ... in 5 seconds"; two_truths_and_a_lie must say two truths and one bluff;
  wrong_answers_only starts "Wrong answers only:"; finish_the_sentence ends with ___.
- Use exactly the name placeholders in the slot. Contests say who wins and how a tie ends.
- normal/teen: no dating pressure, alcohol or innuendo. Nothing coercive, humiliating, dangerous, illegal,
  or about private phone content. Sharing and performing are voluntary; contact is opt-in and says so.
- The safety filter matches single words ("fire", "loser", "climb out"): reword.
Then run: `backend/.venv/Scripts/python.exe content/authored/compact.py check {run} {author}`
Fix only the lines it lists (a collision means write a different idea), re-run until 0 problems, and stop.
"""


def make_rewrite(run: str, keys_file: str) -> None:
    """Split the weak cards listed in KEYS.json (keys from the database) into three packs."""
    import stage5_checkpoint

    keys = json.loads(Path(keys_file).read_text(encoding="utf-8"))  # read before Django changes directory
    stage5_checkpoint.setup_django()
    from apps.content.models import QuestionTemplate
    from library_audit import FIELDS
    folder = ROOT / "batches" / run
    folder.mkdir(parents=True, exist_ok=True)
    size = -(-len(keys) // len(AUTHORS))
    for i, author in enumerate(AUTHORS):
        slots, lines = [], []
        for offset, key in enumerate(keys[i * size: (i + 1) * size]):
            t = QuestionTemplate.objects.get(canonical_key=key)
            loc = t.localizations.get(locale="en")
            row = {name: getattr(t, name) for name in FIELDS}
            row["content_pack"] = "adult_relationship_5k" if "5k" in str(row["content_pack"]) else "core_20k"
            row["adult_category"] = row["adult_category"] or ""
            row["localizations"] = {"en": loc.prompt_text}
            row["options"] = {"en": loc.options_localized or []}
            number = i * size + offset + 1
            slots.append({"n": number, "replaces": key, "row": row})
            lines.append(slot_line(number, row))
        out = f"content/authored/batches/{run}/{author}.txt"
        pack = PACK_HEADER.format(author=author, count=len(slots), out=out, run=run) + "\n" + "\n".join(lines)
        (folder / f"{author}.pack.md").write_text(pack + "\n", encoding="utf-8")
        (folder / f"{author}.slots.json").write_text(json.dumps(slots, ensure_ascii=False), encoding="utf-8")
        print(f"{author}: {len(slots)} cards, pack {len(pack):,} characters")


def read_lines(path: Path) -> dict[int, tuple[str, list[str]]]:
    found: dict = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        parts = raw.strip().split("|")
        if len(parts) >= 2 and parts[0].strip().isdigit():
            options = [o.strip() for o in parts[2].split(";") if o.strip()] if len(parts) > 2 else []
            found[int(parts[0])] = (parts[1].strip(), options)
    return found


def expand(run: str, author: str) -> tuple[Path, list[str]]:
    folder = ROOT / "batches" / run
    slots = json.loads((folder / f"{author}.slots.json").read_text(encoding="utf-8"))
    written = read_lines(folder / f"{author}.txt")
    rows, problems = [], []
    for slot in slots:
        n = slot["n"]
        if n not in written:
            problems.append(f"{n}: no line written")
            continue
        row = {k: v for k, v in slot["row"].items() if k != "_role"}
        text, options = written[n]
        row.update(canonical_key=f"{run}_{author}_{n:03d}", localizations={"en": text}, options={"en": options},
                   topic_tags=[], concept_family=f"{run}_{n:03d}", batch_id=f"{run}_{author}",
                   pack_version=f"agent-{run}")
        row.pop("cvc_meta", None)
        rows.append(row)
    path = folder / f"{author}.jsonl"
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return path, problems


def check(run: str, author: str) -> None:
    import stage5_checkpoint

    path, problems = expand(run, author)
    stage5_checkpoint.setup_django()
    from apps.intelligence.agent_authoring import validate_and_import_authored_files

    slots = json.loads((ROOT / "batches" / run / f"{author}.slots.json").read_text(encoding="utf-8"))
    replaced = {s["replaces"] for s in slots if "replaces" in s}
    # A rewrite may resemble the card it replaces; that is not a duplicate.
    own_old = {s["n"]: s["row"]["localizations"]["en"][:80] for s in slots if "replaces" in s}
    summary = validate_and_import_authored_files([path], dry_run=True)
    for f in summary["failures"]:
        number = int(f.get("key", "_0").rsplit("_", 1)[1])
        if f["kind"] == "semantic_duplicate" and own_old.get(number) and own_old[number] in " ".join(f["reasons"]):
            continue
        problems.append(f"{number}: {'; '.join(f['reasons'])[:200]}")
    others = [ROOT / "batches" / run / f"{a}.jsonl" for a in AUTHORS if a != author]
    library = [c for c in concepts.library_cards() if c["key"] not in replaced]
    library += concepts.shard_cards([p for p in others if p.is_file()])
    for hit in concepts.collisions(concepts.shard_cards([path]), library):
        if hit["score"] >= 0.40:
            problems.append(f"{int(hit['key'].rsplit('_', 1)[1])}: collides with \"{hit['near_text'][:120]}\"")
    history = ROOT / "batches" / run / f"{author}.checks.jsonl"
    with history.open("a", encoding="utf-8") as log:
        log.write(json.dumps({"problems": problems}, ensure_ascii=False) + "\n")
    print("\n".join(problems))
    print(f"{len(problems)} problems")


def dump(path: str, start: int = 1, count: int = 200) -> None:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    for line in lines[start - 1: start - 1 + count]:
        r = json.loads(line)
        extra = [r["game_id"], r["maturity_bucket"], r["targeting_type"], f'{r["primary_mood"]}{r["intensity"]}']
        rel = [x for x in r.get("allowed_relationships", []) if x != "any"]
        if rel:
            extra.append(",".join(rel))
        options = ";".join(r.get("options", {}).get("en", []))
        print(f'{r["canonical_key"].rsplit("_", 1)[1]}|{" ".join(extra)}|{r["localizations"]["en"]}'
              + (f"|{options}" if options else ""))


def patch(path: str, patch_file: str) -> None:
    changes = read_lines(Path(patch_file))
    target = Path(path)
    rows = [json.loads(x) for x in target.read_text(encoding="utf-8").splitlines() if x.strip()]
    done = set()
    for row in rows:
        number = int(row["canonical_key"].rsplit("_", 1)[1])
        if number in changes:
            text, options = changes[number]
            row["localizations"]["en"] = text
            if options:
                row.setdefault("options", {})["en"] = options
            done.add(number)
    target.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"replaced {len(done)} cards; unmatched {sorted(set(changes) - done)}")


SOURCES = {
    "bench": "batches/bench/[abc].jsonl",
    "w06": "batches/snapshots/w06_pre_review/w06_*.jsonl",
    "w04": "batches/stage5_25000/w04_*.jsonl",
}


def source_rows(name: str) -> list[dict]:
    rows = []
    for path in sorted(ROOT.glob(SOURCES[name])):
        rows += [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
    return rows


def blind(per_source: int = 60) -> None:
    """Mix equal samples from each source, same allocation mix, with ids and origin removed."""
    rng = random.Random(306)
    items = []
    for name in SOURCES:
        rows = source_rows(name)
        for bucket, share in ALLOCATION.items():
            pool = [r for r in rows if alloc(r) == bucket]
            items += [(name, r) for r in rng.sample(pool, per_source * share // 200)]
    rng.shuffle(items)
    folder = ROOT / "batches" / "bench"
    lines, key = [], {}
    for number, (name, r) in enumerate(items, 1):
        ident = f"Q{number:03d}"
        key[ident] = {"source": name, "key": r["canonical_key"]}
        options = "; ".join(r.get("options", {}).get("en", []))
        lines.append(f'{ident} [{r["game_id"]}, {r["maturity_bucket"]}, {r["targeting_type"]}, '
                     f'{r["primary_mood"]} {r["intensity"]}] {r["localizations"]["en"]}'
                     + (f" ({options})" if options else ""))
    (folder / "blind.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (folder / "blind_key.json").write_text(json.dumps(key), encoding="utf-8")
    print(f"{len(lines)} cards written to batches/bench/blind.txt")


def score() -> None:
    folder = ROOT / "batches" / "bench"
    key = json.loads((folder / "blind_key.json").read_text(encoding="utf-8"))
    stats = {name: {"cards": 0, "accept": 0, "revise": 0, "reject": 0, "duplicate": 0, "scores": []}
             for name in SOURCES}
    for line in (folder / "blind_scores.txt").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) >= 4 and cells[0] in key:
            row = stats[key[cells[0]]["source"]]
            row["cards"] += 1
            row[{"A": "accept", "R": "revise", "X": "reject"}[cells[1].upper()]] += 1
            row["scores"].append(int(cells[2]))
            row["duplicate"] += cells[3].upper() == "D"
    base = [c for c in concepts.library_cards()
            if not re.match(r"ag5_w0[4-9]_", c["key"])]  # same comparison base for every source
    for name, row in stats.items():
        scores = row.pop("scores")
        row["mean_score"] = round(sum(scores) / max(len(scores), 1), 2)
        row["score_8_plus"] = sum(s >= 8 for s in scores)
        cards = concepts.shard_cards(sorted(ROOT.glob(SOURCES[name])))
        hits = concepts.collisions(cards, list(base))
        row["all_cards"] = len(cards)
        row["registry_hits_030"] = len(hits)
        row["registry_hits_040"] = sum(h["score"] >= 0.40 for h in hits)
    (ROOT / "reports" / "benchmark_scores.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    command, *args = sys.argv[1:]
    if command == "rewrite":
        make_rewrite(*args)
    elif command == "check":
        check(*args)
    elif command == "dump":
        dump(args[0], *map(int, args[1:]))
    elif command == "patch":
        patch(*args)
    elif command == "blind":
        blind()
    elif command == "score":
        score()
    else:
        raise SystemExit(__doc__)
