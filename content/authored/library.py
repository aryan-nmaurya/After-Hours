"""Assemble the 15,000-card library in staging. Never writes to the live database.

    python content/authored/library.py build     # check retained + new cards, drop failures and repeats
    python content/authored/library.py review N  # write blind review files of unreviewed new cards, N per file
    python content/authored/library.py status    # counts against the targets

Inputs: staging/pool.json + staging/judging/verdicts_*.txt (retained cards),
staging/new/*.txt (authored cards), staging/review/keep_*.txt (reviewer's keepers).

Authored file format, one card per line under a section header:
    ## mlt                      (or `## truth cat=couple_romantic_questions` for the couples pack)
    mood|intensity|text|optionA;optionB|flags
The bucket comes from the file name: normal_*, teen_*, adult_*, rel_*.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys

import concepts

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT.parent.parent / "backend"
SHARDS = ROOT / "batches" / "stage5_25000"  # wave 6 cards that the judged pool can still refer to
STAGING = ROOT.parent / "staging"
NEW, REVIEW, OUT = STAGING / "new", STAGING / "review", STAGING / "library"
REPEATS = STAGING / "repeats"
BUCKETS = {"normal": 2400, "teen": 4800, "adult": 4800, "rel": 3000}
FRAME_LIMIT = 4  # cards allowed to open with the same five words

GAMES = {
    "truth": ("truth_or_dare", "truth"), "dare": ("truth_or_dare", "dare"),
    "nhie": ("never_have_i_ever", "statement"), "mlt": ("most_likely_to", "nomination"),
    "wyr": ("would_you_rather", "dilemma"), "tot": ("this_or_that", "binary"),
    "rapid": ("rapid_fire", "rapid"), "five": ("five_second_rule", "five_second"),
    "hot": ("hot_seat", "hot_seat"), "wrong": ("wrong_answers_only", "wrong_answer"),
    "finish": ("finish_the_sentence", "sentence"), "ttl": ("two_truths_and_a_lie", "theme"),
    "ft": ("friendship_test", "preference"),
}
FAMILY = ["siblings", "parent_child", "child_parent", "relatives"]
NON_FAMILY = ["partners", "spouses", "friends", "best_friends", "acquaintances", "colleagues", "unspecified"]
COUPLE = ["partners", "spouses"]
RELATIONS = {
    "bf": ["best_friends", "friends"], "sib": ["siblings"], "fam": FAMILY,
    "acq": ["acquaintances", "colleagues", "unspecified"], "couple": COUPLE, "friends": ["friends", "best_friends"],
}
CONTACT = {"light": "light", "hug": "hug", "cheek": "forehead_cheek_kiss", "lip": "lip_kiss"}
COUPLE_TARGETING = {"MULTI_PAIR", "COUPLE_VS_COUPLE"}


def write_json(path: Path, value) -> None:
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def setup_django() -> None:
    """Load the backend so the live import rules check the cards."""
    sys.path.insert(0, str(BACKEND))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "afterhours.settings")
    os.chdir(BACKEND)
    import django

    django.setup()
    from apps.content import validators

    # Cache pure string normalisation only; every comparison still happens.
    for name in ("normalize_stem", "_tokenize_content", "_core_stemmed_tokens", "_strip_dedup_boilerplate"):
        setattr(validators, name, cache(getattr(validators, name)))


def record(key: str, bucket: str, game_code: str, category: str, line: str) -> dict:
    """Turn one authored line into an import record. Metadata only; the wording is untouched."""
    from apps.content.eligibility import ROMANTIC_WORDING

    cells = [c.strip() for c in line.split("|")]
    mood, intensity, text = cells[0].lower(), int(cells[1]), cells[2]
    options = [o.strip() for o in cells[3].split(";") if o.strip()] if len(cells) > 3 else []
    flags = [f for f in re.split(r"[\s,]+", cells[4].lower()) if f] if len(cells) > 4 else []
    game, kind = GAMES[game_code]
    names = set(re.findall(r"\{([a-z0-9_]+)\}", text))
    # A mood the game does not allow is retagged; the wording never changes.
    mood = {("truth_or_dare", "competitive"): "chaotic", ("never_have_i_ever", "chaotic"): "funny"}.get(
        (game, mood), mood)
    contact = next((CONTACT[f] for f in flags if f in CONTACT), "none")
    relation = next((RELATIONS[f] for f in flags if f in RELATIONS), None)

    if any(n.startswith("couple_") for n in names):
        targeting = "MULTI_PAIR" if "multi" in flags else "COUPLE_VS_COUPLE"
        relation = COUPLE
    elif "partner_name" in names:
        targeting, relation = "PAIR", COUPLE
    elif names & {"target_name", "sibling_name", "friend_name"}:
        targeting = "PAIR"
        if "sibling_name" in names:
            relation = relation or ["siblings"]
    elif "selected_subgroup" in names:
        targeting = "SUBGROUP"
    elif "team" in flags:
        targeting = "TEAM"
    elif "player_name" in names:
        targeting = "INDIVIDUAL"
    else:
        targeting = "ALL_PLAYERS"

    pack = "adult_relationship_5k" if bucket == "rel" else "core_20k"
    maturity = "adult" if bucket == "rel" else bucket
    # A couples-pack card is for partners, except the mixed-group ones; a contest between couples needs two.
    if bucket == "rel" and category != "mixed_group_relationship" and targeting not in COUPLE_TARGETING:
        relation = COUPLE
    if targeting == "ALL_PLAYERS" and maturity == "adult":
        lowered = text.lower()
        several = lowered.startswith("which couple") or "each couple" in lowered
        if category == "couple_vs_couple_competitions" and contact == "none":
            targeting, relation = "COUPLE_VS_COUPLE", COUPLE
        elif several or (category == "multi_couple_challenges" and contact == "none"):
            targeting, relation = "MULTI_PAIR", COUPLE
    sensitive = bucket == "rel" or mood in {"romantic", "spicy"} or contact != "none"
    sensitive = sensitive or any(ROMANTIC_WORDING.search(t) for t in [text, *options])
    if sensitive:
        allowed = [r for r in (relation or NON_FAMILY) if r not in FAMILY] or NON_FAMILY
        prohibited = FAMILY
    else:
        allowed, prohibited = relation or ["any"], []

    if bucket == "rel":
        adult_category = category
    elif maturity != "adult":
        adult_category = ""
    elif targeting in COUPLE_TARGETING:
        adult_category = "multi_couple_group"
    elif sensitive:
        adult_category = "couple_challenges" if relation == COUPLE else "romantic_flirting"
    else:
        adult_category = {"awkward": "awkward_confessions", "deep": "deep_intimate", "funny": "funny_adult"}.get(
            mood, "bold_personal")

    return {
        "canonical_key": key, "content_pack": pack, "adult_category": adult_category, "game_id": game,
        "prompt_kind": kind, "maturity_bucket": maturity, "targeting_type": targeting,
        "min_eligible_pairs": 2 if targeting in COUPLE_TARGETING else (1 if relation == COUPLE else 0),
        "allowed_relationships": list(allowed), "prohibited_relationships": list(prohibited),
        "physical_contact_type": contact, "romantic_contact": contact in {"forehead_cheek_kiss", "lip_kiss"},
        "requires_mutual_willingness": contact != "none",
        "group_size_min": 4 if targeting in COUPLE_TARGETING else 2, "group_size_max": 20,
        "primary_mood": mood, "mood_tags": [mood], "intensity": intensity, "concept_family": key[:48],
        "timer_hint_seconds": 5 if game == "five_second_rule" else None,
        "localizations": {"en": text}, "options": {"en": options}, "batch_id": key.rsplit("_", 1)[0],
        "pack_version": "agent-v2",
    }


def authored() -> tuple[list[dict], list[tuple[str, str]]]:
    rows, broken = [], []
    for path in sorted(NEW.glob("*.txt")):
        bucket = path.stem.split("_", 1)[0]
        game_code, category = None, ""
        for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.strip()
            if not line:
                continue
            key = f"ag6_{path.stem}_{number:05d}"
            if line.startswith("##"):
                words = line[2:].split()
                game_code = words[0] if words and words[0] in GAMES else None
                category = next((w[4:] for w in words if w.startswith("cat=")), "")
                continue
            try:
                rows.append(record(key, bucket, game_code, category, line))
            except (ValueError, IndexError, KeyError) as exc:
                broken.append((key, f"unreadable line: {exc}"))
    return rows, broken


def verdicts() -> dict[str, list[bool]]:
    """Pool id -> one keep/drop vote per verdict file. A bare id means keep."""
    votes: defaultdict[str, list[bool]] = defaultdict(list)
    for path in sorted((STAGING / "judging").glob("verdicts_*.txt")):
        for line in path.read_text(encoding="utf-8").splitlines():
            cells = [c for c in re.split(r"[\s|:,]+", line.strip()) if c]
            if cells and re.fullmatch(r"P\d{5}", cells[0]):
                votes[cells[0]].append(len(cells) == 1 or cells[1].upper() == "K")
    return votes


def retained() -> list[dict]:
    """Cards from the judged pool that a judge kept. Repeated anchor cards need a majority."""
    pool = json.loads((STAGING / "pool.json").read_text(encoding="utf-8"))
    votes, anchors = verdicts(), set(pool["anchor_ids"])
    files = max(len(list((STAGING / "judging").glob("verdicts_*.txt"))), 1)

    def keep(ident):
        if ident in anchors:
            return sum(votes.get(ident, [])) * 2 > files
        return any(votes.get(ident, []))

    return [item for item in pool["items"] if keep(item["id"])]


def fingerprint(row: dict) -> str:
    """Changes when a card's wording changes, so an edited card is reviewed again."""
    return sha256((row["localizations"]["en"] + "|" + ";".join(row["options"]["en"])).encode()).hexdigest()[:16]


def reviewed() -> tuple[set[str], set[str]]:
    """(cards answered by a reviewer, cards kept). A review file counts once its keep file exists."""
    seen, kept = set(), set()
    for index in sorted(REVIEW.glob("index_*.json")):
        answer = REVIEW / f"keep_{index.stem.split('_', 1)[1]}.txt"
        if not answer.is_file():
            continue
        mapping = json.loads(index.read_text(encoding="utf-8"))
        chosen = set(re.findall(r"R\d{4}", answer.read_text(encoding="utf-8")))
        for short, entry in mapping.items():
            seen.add(entry)
            if short in chosen:
                kept.add(entry)
    return seen, kept


def new_rows() -> list[dict]:
    path = OUT / "new_checked.jsonl"
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def build() -> None:
    setup_django()
    from apps.content.readability import reading_report
    from apps.content.validators import game_shape_problem, normalize_stem
    from apps.intelligence.agent_authoring import AuthoredTemplateRecord, _validate_record_deterministically

    OUT.mkdir(parents=True, exist_ok=True)
    database = {c["key"]: c for c in concepts.library_cards()}
    old = []
    for item in retained():
        live = database.get(item["ref"])
        old.append({"key": item["ref"], "origin": item["origin"], "game": item["game"], "text": item["text"],
                    "options": item["options"], "bucket": live["bucket"] if live else None})

    new, problems = authored()
    # The database stores each wording once, retired cards included.
    from apps.content.models import QuestionTemplate
    from apps.content.validators import compute_canonical_hash

    stored = dict(QuestionTemplate.objects.values_list("canonical_hash", "canonical_key"))
    checked = []
    for row in new:
        text, options = row["localizations"]["en"], row["options"]["en"]
        try:
            reasons = _validate_record_deterministically(AuthoredTemplateRecord.model_validate(row))
        except ValueError as exc:
            reasons = [str(exc).replace("\n", " ")[:160]]
        report = reading_report(text, options)
        if report.level == "rewrite":
            reasons.append("; ".join(report.reasons))
        if row["maturity_bucket"] == "teen" and row["primary_mood"] == "romantic":
            reasons.append("no romantic cards for teenagers in new content")
        owner = stored.get(compute_canonical_hash(row["game_id"], text), row["canonical_key"])
        if owner != row["canonical_key"]:
            reasons.append("same wording as a card already stored")
        shape = game_shape_problem(row["game_id"], text, options)
        if shape and shape not in reasons:
            reasons.append(shape)
        if reasons:
            problems.append((row["canonical_key"], reasons[0]))
        else:
            checked.append(row)

    def whole(game, text, options):
        """Option games share their lead-in, so the options are part of the card's concept."""
        return " ".join([text, *options]) if game in {"this_or_that", "rapid_fire", "friendship_test"} else text

    def as_card(key, game, text, options):
        return {"key": key, "game": game, "text": whole(game, text, options)}

    index_cards = [as_card(c["key"], c["game"], c["text"], c["options"]) for c in old]
    fresh_cards = [as_card(r["canonical_key"], r["game_id"], r["localizations"]["en"], r["options"]["en"])
                   for r in checked]
    index = concepts.Index([dict(c) for c in index_cards + fresh_cards])
    index.cards, index.postings = [], defaultdict(list)
    for card in index_cards:
        index.add(card)
    seen = {normalize_stem(c["text"]) for c in index_cards}
    frames: Counter = Counter()
    accepted = []
    # Cards a reviewer already kept go first, so a later batch can never push one out as a repeat.
    _, kept = reviewed()
    pairs = sorted(zip(checked, fresh_cards, strict=True), key=lambda pair: fingerprint(pair[0]) not in kept)
    for row, card in pairs:
        stem = normalize_stem(card["text"])
        opener = re.sub(r"^(never have i ever|would you rather|(who|which couple) is most likely to|"
                        r"wrong answers only|two truths and a lie)\W*", "", row["localizations"]["en"].lower())
        words = re.findall(r"[a-z{}_0-9']+", opener)[:5]
        frame = (row["game_id"], " ".join(words))
        score, shared, other = index.nearest(card)
        if stem in seen or (other and score >= 0.62 and shared >= 3):
            problems.append((row["canonical_key"], f"repeat of: {other['text'] if other else card['text']}"))
        elif len(words) == 5 and frames[frame] >= FRAME_LIMIT:
            problems.append((row["canonical_key"], "same opening used too often"))
        else:
            seen.add(stem)
            frames[frame] += 1
            index.add(card)
            accepted.append(row)

    (OUT / "new_checked.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in accepted), encoding="utf-8")
    write_json(OUT / "retained.json", old)
    (OUT / "rejected.txt").write_text("".join(f"{k}|{why}\n" for k, why in problems), encoding="utf-8")
    print(f"retained {len(old):,}; new authored {len(new):,}, passed checks {len(accepted):,}, "
          f"failed {len(problems):,}")
    for why, n in Counter(w.split(":")[0][:70] for _, w in problems).most_common(8):
        print(f"  {n:5d} {why}")


def review(per_file: int) -> None:
    REVIEW.mkdir(parents=True, exist_ok=True)
    issued = set()
    for index in REVIEW.glob("index_*.json"):
        issued |= set(json.loads(index.read_text(encoding="utf-8")).values())
    todo = [r for r in new_rows() if fingerprint(r) not in issued]

    def order(row):
        setting, action, stems = concepts.signature(row["game_id"], row["localizations"]["en"])
        return (row["game_id"], setting, action, sorted(stems)[:3], row["canonical_key"])

    todo.sort(key=order)
    start = len(list(REVIEW.glob("index_*.json"))) + 1
    for number, offset in enumerate(range(0, len(todo), per_file), start):
        chunk = todo[offset: offset + per_file]
        mapping, lines = {}, []
        for i, row in enumerate(chunk, 1):
            short = f"R{i:04d}"
            mapping[short] = fingerprint(row)
            options = f' ({"; ".join(row["options"]["en"])})' if row["options"]["en"] else ""
            lines.append(f'{short} [{row["game_id"]} {row["maturity_bucket"]} {row["primary_mood"]}] '
                         f'{row["localizations"]["en"]}{options}')
        (REVIEW / f"cards_{number:03d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        write_json(REVIEW / f"index_{number:03d}.json", mapping)
        print(f"review/cards_{number:03d}.txt: {len(chunk)} cards")


def dropped() -> set[str]:
    """Cards a repeat reviewer removed: `drop_NNN.txt` lists ids from `index_NNN.json`."""
    out: set[str] = set()
    for index in REPEATS.glob("index_*.json"):
        answer = REPEATS / f"drop_{index.stem.split('_', 1)[1]}.txt"
        if answer.is_file():
            mapping = json.loads(index.read_text(encoding="utf-8"))
            out |= {mapping[i] for i in re.findall(r"D\d{5}", answer.read_text(encoding="utf-8")) if i in mapping}
    return out


def kept_cards() -> list[dict]:
    """The staged library: kept old cards plus reviewer-kept new ones, minus removed repeats."""
    gone, cards = dropped(), []
    for card in json.loads((OUT / "retained.json").read_text(encoding="utf-8")):
        cards.append({"entry": card["key"], "game": card["game"], "text": card["text"], "options": card["options"],
                      "old": card})
    _, kept = reviewed()
    for row in new_rows():
        entry = fingerprint(row)
        if entry in kept:
            cards.append({"entry": entry, "game": row["game_id"], "text": row["localizations"]["en"],
                          "options": row["options"]["en"], "row": row})
    return [c for c in cards if c["entry"] not in gone]


def shown(card: dict) -> str:
    options = f' ({"; ".join(card["options"])})' if card["options"] else ""
    return f'[{card["game"]}] {card["text"]}{options}'


def write_repeat_file(cards: list[dict], blocks: list[list[int]], headers: bool) -> None:
    REPEATS.mkdir(parents=True, exist_ok=True)
    number = len(list(REPEATS.glob("index_*.json"))) + 1
    mapping, lines = {}, []
    for group, block in enumerate(blocks, 1):
        if headers:
            lines.append(f"# group {group}")
        for position in block:
            short = f"D{len(mapping) + 1:05d}"
            mapping[short] = cards[position]["entry"]
            lines.append(f"{short} {shown(cards[position])}")
    (REPEATS / f"cards_{number:03d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_json(REPEATS / f"index_{number:03d}.json", mapping)
    print(f"repeats/cards_{number:03d}.txt: {len(mapping)} cards")


def sweep(per_file: int) -> None:
    """Every card once, look-alikes side by side: same game, then setting, then rarest shared word."""
    cards = kept_cards()
    signed = [concepts.signature(c["game"], " ".join([c["text"], *c["options"]])) for c in cards]
    uses = Counter(word for _, _, stems in signed for word in stems)

    def order(position):
        setting, action, stems = signed[position]
        rare = sorted((w for w in stems if uses[w] > 1), key=lambda w: (uses[w], w))
        return (cards[position]["game"], setting, rare[:2], action)

    positions = sorted(range(len(cards)), key=order)
    for offset in range(0, len(positions), per_file):
        write_repeat_file(cards, [positions[offset: offset + per_file]], headers=False)


def pairs(per_file: int) -> None:
    """Groups of cards that share distinctive words, across games and age groups."""
    cards = kept_cards()
    plain = [{"key": str(i), "game": c["game"], "text": " ".join([c["text"], *c["options"]])}
             for i, c in enumerate(cards)]
    index = concepts.Index([dict(c) for c in plain])
    near: defaultdict[int, set[int]] = defaultdict(set)
    for i, card in enumerate(index.cards):
        dot: Counter = Counter()
        shared: Counter = Counter()
        for word in card["stems"]:
            posting = index.postings[word]
            if len(posting) > 150:
                continue
            for j in posting:
                if j > i:
                    dot[j] += index.weight(word) ** 2
                    shared[j] += 1
        for j, value in dot.items():
            score = value / (card["norm"] * index.cards[j]["norm"])
            if (score >= 0.50 and shared[j] >= 2) or (score >= 0.40 and shared[j] >= 3):
                near[i].add(j)
                near[j].add(i)
    # A group made only of cards a repeat reviewer has already seen is not asked about again.
    judged = {entry for index in REPEATS.glob("index_*.json")
              for entry in json.loads(index.read_text(encoding="utf-8")).values()}
    taken: set[int] = set()
    groups = []
    for i in sorted(near, key=lambda n: (-len(near[n]), n)):
        if i in taken:
            continue
        group = [i, *sorted(j for j in near[i] if j not in taken)]
        if len(group) > 1 and any(cards[position]["entry"] not in judged for position in group):
            taken.update(group)
            groups.append(group)
    batch, size = [], 0
    for group in groups:
        batch.append(group)
        size += len(group)
        if size >= per_file:
            write_repeat_file(cards, batch, headers=True)
            batch, size = [], 0
    if batch:
        write_repeat_file(cards, batch, headers=True)
    print(f"{len(groups)} groups, {sum(map(len, groups))} cards")


SPECIAL_TARGETING = {"SUBGROUP", "TEAM", "MULTI_PAIR", "COUPLE_VS_COUPLE"}
FINAL = STAGING / "final_selection.json"
FACTS = ("content_pack", "maturity_bucket", "targeting_type", "intensity", "game_id", "adult_category",
         "primary_mood", "physical_contact_type")


def category_of(facts: dict) -> str:
    return "rel" if "5k" in str(facts["content_pack"]) else facts["maturity_bucket"]


def described() -> tuple[list[dict], Counter]:
    """Every staged card with its category and coverage facts, and how many curated cards already fill each."""
    import sqlite3

    db = sqlite3.connect(f"file:{concepts.DB.as_posix()}?mode=ro", uri=True)
    live = {r[0]: r[1:] for r in db.execute(
        f"select canonical_key, {', '.join(FACTS)}, provenance, review_status from content_questiontemplate")}
    db.close()
    wave6 = {}
    for path in SHARDS.glob("w06_*.jsonl"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                wave6[row["canonical_key"]] = row
    cards = []
    for card in kept_cards():
        facts = card.get("row")
        if facts is None:
            key = card["old"]["key"]
            facts = dict(zip(FACTS, live[key], strict=False)) if key in live else wave6.get(key)
        if facts is not None:  # the one source sentence never got an age group or mood
            cards.append({**card, "category": category_of(facts), "facts": facts})
    curated = Counter(category_of(dict(zip(FACTS, values, strict=False))) for values in live.values()
                      if values[-2] == "curated" and values[-1] in {"draft", "approved"})
    return cards, curated


def select() -> None:
    """Choose exactly the target number per category and write the chosen ids.

    Cards for rare mechanics (small groups, couple contests, contact, intensity 4-5) are always taken. The rest
    are interleaved by game (couples pack: by category) in proportion to the planned mix, so any surplus comes
    out of the most over-represented group first. Plain wording and rarer moods go first within a group.
    """
    sys.path.insert(0, str(BACKEND))
    from apps.content.quotas import EXPANSION_5K_QUOTAS, QUOTA_MATRIX
    from apps.content.readability import reading_report

    cards, curated = described()
    weight: Counter = Counter()
    for (game, _), per_bucket in QUOTA_MATRIX.items():
        for bucket, count in per_bucket.items():
            weight[(bucket, game)] += count
    for name, count in EXPANSION_5K_QUOTAS.items():
        weight[("rel", name)] = count

    chosen = []
    for category, target in BUCKETS.items():
        pool = [c for c in cards if c["category"] == category]
        moods = Counter(c["facts"]["primary_mood"] for c in pool)
        groups: defaultdict[str, list] = defaultdict(list)
        ranked = []
        pairs_here = Counter((c["facts"]["game_id"], c["facts"]["primary_mood"]) for c in pool)
        for card in pool:
            facts = card["facts"]
            # A game and mood pair with very few cards would run out in one sitting, so none of them is held back.
            if (facts["targeting_type"] in SPECIAL_TARGETING or facts["intensity"] >= 4
                    or facts["physical_contact_type"] != "none"
                    or pairs_here[(facts["game_id"], facts["primary_mood"])] <= 20):
                ranked.append((-1.0, card["entry"]))
            else:
                groups[facts["adult_category"] if category == "rel" else facts["game_id"]].append(card)
        for name, members in groups.items():
            members.sort(key=lambda c: (reading_report(c["text"], c["options"]).level != "plain",
                                        moods[c["facts"]["primary_mood"]], sha256(c["entry"].encode()).hexdigest()))
            share = weight[(category, name)] or 1
            ranked += [((position + 1) / share, card["entry"]) for position, card in enumerate(members)]
        ranked.sort()
        need = target - curated[category]
        chosen += [entry for _, entry in ranked[:need]]
        print(f"{category}: {len(pool):,} available, {curated[category]} curated, need {need:,}, "
              f"chosen {min(need, len(ranked)):,}" + (f", SHORT {need - len(ranked)}" if need > len(ranked) else ""))
    write_json(FINAL, chosen)
    print(f"{len(chosen) + sum(curated.values()):,} cards in the final library")


def final_cards() -> list[dict]:
    """The selected cards, or every kept card before `select` has run."""
    if not FINAL.is_file():
        return kept_cards()
    chosen = set(json.loads(FINAL.read_text(encoding="utf-8")))
    return [c for c in kept_cards() if c["entry"] in chosen]


def status() -> None:
    old = json.loads((OUT / "retained.json").read_text(encoding="utf-8"))
    rows = new_rows()
    seen, kept = reviewed()
    gone = dropped()
    good = [r for r in rows if fingerprint(r) in kept and fingerprint(r) not in gone]
    old = [c for c in old if c["key"] not in gone]
    print(f"removed as repeats: {len(gone):,}")
    kept_old = Counter((c["origin"], c["bucket"]) for c in old)
    fresh = Counter("rel" if r["content_pack"] != "core_20k" else r["maturity_bucket"] for r in good)
    waiting = sum(1 for r in rows if fingerprint(r) not in seen)
    print("retained (origin, bucket):", dict(kept_old))
    print(f"new kept: {len(good):,} {dict(fresh)}; reviewed {len(rows) - waiting:,}; awaiting review {waiting:,}")
    print("targets:", BUCKETS, "total", sum(BUCKETS.values()))
    print("running total:", len(old) + len(good))
    print("new kept by game:", dict(Counter(r["game_id"] for r in good)))
    print("new kept by mood:", dict(Counter(r["primary_mood"] for r in good)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    command, *args = sys.argv[1:]
    if command == "build":
        build()
    elif command == "review":
        review(int(args[0]) if args else 800)
    elif command == "status":
        status()
    elif command == "select":
        select()
    elif command == "pairs":
        pairs(int(args[0]) if args else 1200)
    elif command == "sweep":
        sweep(int(args[0]) if args else 1500)
    else:
        raise SystemExit(__doc__)
