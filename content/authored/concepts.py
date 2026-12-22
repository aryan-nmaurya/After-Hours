"""Local concept registry for authored cards: build, search, check and audit.

No model or network calls. It reads the database read-only and writes only the
registry file and audit reports. Detection is lexical plus coarse setting/action
signatures, so a pure paraphrase can still pass; editorial review stays required.

    python content/authored/concepts.py build
    python content/authored/concepts.py search "seagull steals chips on a ferry"
    python content/authored/concepts.py check path/to/shard.jsonl [more.jsonl]
    python content/authored/concepts.py audit
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re
import sqlite3
import sys

ROOT = Path(__file__).resolve().parent
DB = ROOT.parent.parent / "backend" / "db.sqlite3"
REGISTRY = ROOT / "registry" / "concepts.sqlite"
REPORTS = ROOT / "reports"

STOP = set("""a an the and or but if to of in on at for with without your you yours they them their theirs he she
his her its it is are am was were be been being do does did done who whom which what when where why how that
this these those there here then than so as by from into onto out up down off over under again just only ever
never have has had i me my we us our would could should will can may might must not no yes most likely rather
name names three one two four five real true truth truths tell told share shares say says give gives make makes
made get gets got take takes first next last each both couple pair player partner target friend sibling someone
somebody anyone everyone everybody thing things something anything exact actually really very still even also
more less other another some any all every own about before after during until while because like way time
seconds second wrong answers answer theme optional skip anytime bluff bluffs lie lies story stories fake
believable pick choose between instead prefer vs versus round turn group table room finish sentence dare
rule guess whose""".split())

SYNONYMS = {
    "spouse": "partner", "selfie": "photo", "picture": "photo", "pic": "photo",
    "cellphone": "phone", "mobile": "phone", "flat": "apartment", "film": "movie", "cinema": "movie",
    "cab": "taxi", "puppy": "dog", "kitten": "cat", "trousers": "pants", "biscuit": "cookie",
    "soda": "drink", "beverage": "drink", "supper": "dinner", "vacation": "holiday", "trip": "journey",
    "boss": "manager", "class": "school", "classroom": "school", "gift": "present", "kid": "child",
    "grandma": "grandparent", "grandpa": "grandparent", "grandmother": "grandparent",
    "grandfather": "grandparent", "mum": "parent", "mom": "parent", "dad": "parent",
}

SETTINGS = {
    "kitchen": "kitchen recipe cook stove oven fridge spatula saucepan",
    "dining": "dinner lunch brunch restaurant waiter menu",
    "cafe": "cafe coffee barista",
    "market": "market stall vendor bargain haggle",
    "supermarket": "supermarket grocery trolley checkout aisle",
    "library": "library librarian bookshelf",
    "school": "school teacher homework exam recess",
    "office": "office meeting coworker colleague manager printer",
    "transit": "bus train metro subway station platform commute",
    "air": "airport flight airplane luggage boarding",
    "car": "car road drive highway fuel parking",
    "boat": "ferry boat cruise deck harbour",
    "camping": "camp tent campfire cabin hike trail",
    "beach": "beach sand swim pool sunscreen",
    "weather": "rain snow storm umbrella monsoon",
    "wedding": "wedding bride groom reception",
    "party": "party birthday cake balloon",
    "festival": "festival fair parade concert stage",
    "gaming": "game board card cards chess monopoly console",
    "sport": "match team race sports coach gym",
    "music": "song playlist dance sing music",
    "screen": "movie show series episode netflix",
    "phone": "phone text chat message call app",
    "photo": "photo camera album",
    "home": "sofa couch living bedroom bathroom balcony stairs lift",
    "chores": "laundry dishes clean vacuum trash chore",
    "garden": "garden plant soil seed",
    "pets": "dog cat pet goldfish",
    "health": "doctor dentist clinic waiting pharmacy",
    "neighbour": "neighbour neighbor doorbell parcel delivery",
    "family": "parent grandparent cousin aunt uncle relative",
    "childhood": "childhood toy bicycle playground cartoon",
    "money": "money salary paycheck wallet rent shop buy",
    "night": "midnight night moon sleep alarm",
    "museum": "museum gallery statue exhibit",
    "moving": "moving boxes landlord furniture",
}

ACTIONS = [
    ("bluff", r"\b(bluff|lie|lies|fake|invented|fabrication|decoy)\b"),
    ("list", r"\bname (3|three|\d)\b"),
    ("perform", r"\b(act|perform|mime|impression|impersonat\w+|voice|sing|dance|pose|demonstrat\w+|narrat\w+|recreate|reenact)\b"),
    ("invent", r"\b(invent|pitch|design|create|rename|slogan|announce)\b"),
    ("private", r"\b(whisper|privately)\b"),
    ("affection", r"\b(compliment|hug|kiss|hold hands|appreciat\w+|thank)\b"),
    ("guess", r"\bguess\b"),
    ("contest", r"\b(point to|point at|vote|score|wins|winner|battle|race|tie)\b"),
    ("build", r"\b(draw|build|sketch|stack|fold)\b"),
    ("story", r"\b(tell|describe|recall|remember|confess|reveal|share)\b"),
]
GAME_ACTION = {"most_likely_to": "nominate", "would_you_rather": "choose", "this_or_that": "choose",
               "rapid_fire": "choose", "never_have_i_ever": "confess", "finish_the_sentence": "complete",
               "two_truths_and_a_lie": "bluff", "wrong_answers_only": "absurd", "five_second_rule": "list",
               "friendship_test": "predict", "hot_seat": "answer", "truth_or_dare": "answer"}


def stem(word: str) -> str:
    word = word[:-2] if word.endswith("'s") else word
    for suffix in ("ingly", "edly", "ings", "ing", "ies", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) > len(suffix) + 2:
            word = word[: -len(suffix)] + ("y" if suffix == "ies" else "")
            break
    return word[:-1] if len(word) > 4 and word.endswith("e") else word


def tokens(text: str) -> list[str]:
    text = re.sub(r"\{[a-z0-9_]+\}", " ", text.lower()).replace("\u2019", "'")
    words = re.findall(r"[a-z]+(?:'s)?", text)
    return [stem(SYNONYMS.get(w, w)) for w in words if w not in STOP and len(w) > 2]


_SETTING_STEMS = {name: {stem(SYNONYMS.get(w, w)) for w in words.split()} for name, words in SETTINGS.items()}


def signature(game: str, text: str) -> tuple[str, str, set[str]]:
    stems = set(tokens(text))
    scored = sorted(((len(stems & words), name) for name, words in _SETTING_STEMS.items()), reverse=True)
    setting = scored[0][1] if scored[0][0] else "other"
    low = text.lower()
    action = next((name for name, pattern in ACTIONS if re.search(pattern, low)), GAME_ACTION.get(game, "answer"))
    return setting, action, stems


class Index:
    """IDF-weighted overlap between cards, with an inverted index."""

    def __init__(self, cards: list[dict]):
        df: Counter = Counter()
        for card in cards:
            card["setting"], card["action"], card["stems"] = signature(card["game"], card["text"])
            df.update(card["stems"])
        self.total = max(len(cards), 1)
        self.df = df
        self.cards: list[dict] = []
        self.postings: defaultdict[str, list[int]] = defaultdict(list)
        for card in cards:
            self.add(card)

    def weight(self, word: str) -> float:
        return math.log((self.total + 1) / (self.df.get(word, 0) + 1)) + 0.1

    def norm(self, card: dict) -> float:
        return math.sqrt(sum(self.weight(w) ** 2 for w in card["stems"])) or 1.0

    def add(self, card: dict) -> None:
        if "stems" not in card:
            card["setting"], card["action"], card["stems"] = signature(card["game"], card["text"])
        card["norm"] = self.norm(card)
        for word in card["stems"]:
            self.postings[word].append(len(self.cards))
        self.cards.append(card)

    def nearest(self, card: dict) -> tuple[float, int, dict | None]:
        """Best (score, shared word count, card) among indexed cards."""
        if "stems" not in card:
            card["setting"], card["action"], card["stems"] = signature(card["game"], card["text"])
        norm = self.norm(card)
        dot: Counter = Counter()
        shared: Counter = Counter()
        for word in card["stems"]:
            posting = self.postings.get(word, ())
            if len(posting) > max(self.total * 0.05, 50):
                continue
            w2 = self.weight(word) ** 2
            for i in posting:
                dot[i] += w2
                shared[i] += 1
        best = (0.0, 0, None)
        for i, value in dot.items():
            other = self.cards[i]
            if other["key"] == card.get("key"):
                continue
            score = value / (norm * other["norm"])
            if other["setting"] == card["setting"] != "other" and other["action"] == card["action"]:
                score += 0.06
            if score > best[0]:
                best = (score, shared[i], other)
        return best


def is_concept_hit(score: float, shared: int) -> bool:
    return (score >= 0.40 and shared >= 2) or (score >= 0.30 and shared >= 3)


def parts(key: str) -> tuple[str, str, int]:
    match = re.match(r"(ag\d?_w\d+)_([a-z]+)_(\d+)$", key)
    return (match.group(1), match.group(2), int(match.group(3))) if match else ("other", "", 0)


def library_cards() -> list[dict]:
    with sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True) as db:
        rows = db.execute(
            "select t.canonical_key, t.game_id, t.maturity_bucket, t.targeting_type, t.primary_mood, l.prompt_text "
            "from content_questiontemplate t join content_questionlocalization l on l.template_id = t.id "
            "where l.locale = 'en' and l.is_archived = 0 and t.review_status != 'rejected' order by t.canonical_key"
        ).fetchall()
    return [dict(zip(("key", "game", "bucket", "targeting", "mood", "text"), row)) for row in rows]


def shard_cards(paths) -> list[dict]:
    cards = []
    for path in paths:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                cards.append({"key": r["canonical_key"], "game": r["game_id"], "bucket": r["maturity_bucket"],
                              "targeting": r["targeting_type"], "mood": r["primary_mood"],
                              "text": r["localizations"]["en"]})
    return cards


def build(extra=()) -> int:
    cards = library_cards() + shard_cards(extra)
    Index(cards)
    REGISTRY.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(REGISTRY)
    with db:
        db.execute("drop table if exists concepts")
        db.execute("create virtual table concepts using fts5(key unindexed, game unindexed, setting, action, text, "
                   "tokenize='porter unicode61')")
        db.executemany("insert into concepts values (?,?,?,?,?)",
                       [(c["key"], c["game"], c["setting"], c["action"], c["text"]) for c in cards])
    db.close()
    return len(cards)


def search(query: str, limit: int = 5) -> list[tuple]:
    words = [w for w in re.findall(r"[a-z]+", query.lower()) if w not in STOP and len(w) > 2]
    if not words or not REGISTRY.is_file():
        return []
    db = sqlite3.connect(REGISTRY)
    try:
        return db.execute("select key, setting, action, text from concepts where concepts match ? order by rank limit ?",
                          (" OR ".join(words), limit)).fetchall()
    finally:
        db.close()


def collisions(new: list[dict], library: list[dict]) -> list[dict]:
    index = Index(library + new)  # word weights must come from everything being compared
    index.cards, index.postings = [], defaultdict(list)
    for card in library:
        index.add(card)
    hits = []
    for card in new:
        score, shared, other = index.nearest(card)
        if other and is_concept_hit(score, shared):
            hits.append({"key": card["key"], "text": card["text"], "score": round(score, 2),
                         "near_key": other["key"], "near_text": other["text"]})
        index.add(card)
    return hits


def check(paths) -> list[dict]:
    new = shard_cards(paths)
    keys = {c["key"] for c in new}
    return collisions(new, [c for c in library_cards() if c["key"] not in keys])


def frame(text: str) -> str:
    text = re.sub(r"\{[a-z0-9_]+\}", "{x}", text.lower())
    return " ".join(re.findall(r"[a-z{}0-9']+", text)[:4])


def audit() -> None:
    cards = [c for c in library_cards() if c["key"].startswith("ag")]
    cards.sort(key=lambda c: (parts(c["key"])[0], c["key"]))
    hits = collisions(cards, [])
    by_key = {parts(c["key"]): c for c in cards}
    slot: Counter = Counter()
    slot_total: Counter = Counter()
    for (wave, role, number), card in by_key.items():
        prefix, _, n = wave.rpartition("_w")
        earlier = by_key.get((f"{prefix}_w{int(n) - 1:02d}", role, number)) if n.isdigit() else None
        if earlier:
            slot_total[wave] += 1
            a, b = card["stems"], earlier["stems"]
            if a and b and len(a & b) / len(a | b) >= 0.18 and card["game"] == earlier["game"]:
                slot[wave] += 1
    frames = Counter(frame(c["text"]) for c in cards)
    words = Counter(w for c in cards for w in c["stems"])
    wave_total = Counter(parts(c["key"])[0] for c in cards)
    wave_hits = Counter(parts(h["key"])[0] for h in hits)
    summary = {
        "cards": len(cards),
        "concept_hits": len(hits),
        "concept_hits_by_wave": {w: [wave_hits[w], wave_total[w]] for w in sorted(wave_total)},
        "same_slot_echo_by_wave": {w: [slot[w], slot_total[w]] for w in sorted(slot_total)},
        "cards_opening_with_a_frame_used_10_times_or_more": sum(n for n in frames.values() if n >= 10),
        "top_opening_frames": frames.most_common(20),
        "top_words": words.most_common(40),
    }
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "concept_audit.json").write_text(
        json.dumps({"summary": summary, "hits": hits}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "search", "check", "audit"])
    parser.add_argument("values", nargs="*")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if args.command == "build":
        print(f"{build(args.values):,} concepts in {REGISTRY}")
    elif args.command == "search":
        for key, setting, action, text in search(" ".join(args.values)):
            print(f"{key} [{setting}/{action}] {text}")
    elif args.command == "check":
        hits = check(args.values)
        for h in hits:
            print(f"{h['key']} {h['score']}: {h['text']}\n    ~ {h['near_key']}: {h['near_text']}")
        print(f"{len(hits)} concept collisions")
    else:
        audit()


if __name__ == "__main__":
    main()
