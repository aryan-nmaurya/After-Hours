"""Repair imported DRAFT cards. Dry run unless --commit. Never approves anything.

    python content/authored/repair.py safety [--commit]     # fix drafts listed in reports/library_safety.json
    python content/authored/repair.py pairs                 # write repetition pairs for a reviewer to judge
    python content/authored/repair.py replace [--commit]    # give confirmed repeats reviewed wave 6 text
    python content/authored/repair.py rewrites RUN [--commit]  # apply a reviewed compact.py rewrite run

Card IDs are kept and no card is added. Every change is logged with its
previous values in reports/repairs/, so it can be restored.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
import shutil
import sys

import concepts
import stage5_checkpoint

stage5_checkpoint.setup_django()

from django.db import transaction  # noqa: E402

from apps.content.models import QuestionTemplate, ReviewStatus  # noqa: E402
from apps.content.quotas import QUOTA_MATRIX  # noqa: E402
from apps.content.readability import reading_report  # noqa: E402
from apps.content.validators import compute_canonical_hash, compute_semantic_fingerprint  # noqa: E402
from apps.intelligence.agent_authoring import (  # noqa: E402
    AuthoredTemplateRecord,
    _validate_record_deterministically,
    validate_and_import_authored_files,
)
from library_audit import FIELDS  # noqa: E402

REPORTS = stage5_checkpoint.REPORTS
LOGS = REPORTS / "repairs"
NON_FAMILY = ["partners", "spouses", "friends", "best_friends", "acquaintances", "colleagues", "unspecified"]
FAMILY = ["siblings", "parent_child", "child_parent", "relatives"]
JUDGE_THRESHOLD = 0.40
# Copied from a replacement candidate; the old card keeps its ID, pack and age group.
CONTENT_FIELDS = [
    "game_id", "prompt_kind", "targeting_type", "min_eligible_pairs", "allowed_relationships",
    "prohibited_relationships", "physical_contact_type", "romantic_contact", "requires_mutual_willingness",
    "privacy_level", "group_size_min", "group_size_max", "primary_mood", "mood_tags", "intensity",
    "concept_family", "topic_tags", "timer_hint_seconds", "adult_category",
]


def record_of(template, changes: dict) -> dict:
    loc = template.localizations.get(locale="en")
    data = {name: getattr(template, name) for name in FIELDS}
    data["concept_family"] = (data["concept_family"] or "unknown")[:48]
    data["adult_category"] = data["adult_category"] or ""
    data["content_pack"] = "adult_relationship_5k" if "5k" in str(data["content_pack"]) else "core_20k"
    data["localizations"] = {"en": changes.get("text", loc.prompt_text)}
    data["options"] = {"en": changes.get("options", loc.options_localized or [])}
    data.update({k: v for k, v in changes.items() if k not in {"text", "options"}})
    return data


def problems_in(data: dict) -> list[str]:
    try:
        return _validate_record_deterministically(AuthoredTemplateRecord.model_validate(data))
    except ValueError as exc:
        return [str(exc)[:160]]


def mechanical(template, reasons: list[str], manual: dict) -> dict:
    """Field changes a rule dictates. Wording changes come only from the hand-written manual file."""
    joined = " ".join(reasons)
    changes: dict = {}
    if "timer_hint_seconds=5" in joined:
        changes["timer_hint_seconds"] = 5
    if "intensity>=4" in joined:
        changes["intensity"] = 4
    if "intensity=5" in joined:
        changes["intensity"] = 5
    if "intensity must be 1 or 2" in joined:
        changes["intensity"] = 2
    if "family types" in joined:
        changes["prohibited_relationships"] = sorted(set(template.prohibited_relationships or []) | set(FAMILY))
        kept = [r for r in template.allowed_relationships or [] if r not in FAMILY and r != "any"]
        changes["allowed_relationships"] = kept or NON_FAMILY
    changes.update(manual.get(template.canonical_key, {}))
    return changes


def apply(template, changes: dict) -> dict:
    """Write the changes to a draft and return the previous values."""
    loc = template.localizations.get(locale="en")
    before = {}
    for name, value in changes.items():
        if name == "text":
            before[name] = loc.prompt_text
            loc.prompt_text = value
        elif name == "options":
            before[name] = loc.options_localized
            loc.options_localized = value
        else:
            before[name] = getattr(template, name)
            setattr(template, name, value)
    if "primary_mood" in changes:
        before["mood_weights"] = template.mood_weights
        template.mood_weights = {m: (1.0 if m == template.primary_mood else 0.6) for m in template.mood_tags}
    if "text" in changes:
        template.canonical_hash = compute_canonical_hash(template.game_id, loc.prompt_text)
        template.semantic_cluster_id = compute_semantic_fingerprint(loc.prompt_text)
    template.save()
    loc.save()
    return before


def backup() -> None:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target = stage5_checkpoint.BACKEND / "backups" / f"db-before-repair-{stamp}.sqlite3"
    shutil.copy2(stage5_checkpoint.BACKEND / "db.sqlite3", target)
    print(f"database backed up to {target.name}")


def log(name: str, entries: list[dict]) -> None:
    LOGS.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (LOGS / f"{name}_{stamp}.jsonl").write_text(
        "".join(json.dumps(e, ensure_ascii=False) + "\n" for e in entries), encoding="utf-8")


def safety(commit: bool) -> None:
    report = json.loads((REPORTS / "library_safety.json").read_text(encoding="utf-8"))
    manual_path = REPORTS / "safety_manual_fixes.json"
    manual = json.loads(manual_path.read_text(encoding="utf-8")) if manual_path.is_file() else {}
    plan, unfixed = [], []
    for item in report["findings"]:
        template = QuestionTemplate.objects.get(canonical_key=item["key"])
        if template.review_status != ReviewStatus.DRAFT or template.provenance != "agent":
            unfixed.append((item["key"], "not an agent draft; needs your decision"))
            continue
        changes = mechanical(template, item["reasons"], manual)
        left = problems_in(record_of(template, changes))
        if not changes or left:
            unfixed.append((item["key"], "; ".join(left or item["reasons"])[:150]))
        else:
            plan.append((template, changes))
    print(f"{len(plan)} drafts can be fixed; {len(unfixed)} remain")
    for key, why in unfixed:
        print(f"  {key}: {why}")
    if commit and plan:
        backup()
        with transaction.atomic():
            entries = [{"key": t.canonical_key, "after": c, "before": apply(t, c)} for t, c in plan]
        log("safety", entries)
        print(f"committed {len(entries)} fixes")


def pairs() -> None:
    audit = json.loads((REPORTS / "concept_audit.json").read_text(encoding="utf-8"))
    drafts = set(QuestionTemplate.objects.filter(review_status=ReviewStatus.DRAFT, provenance="agent")
                 .values_list("canonical_key", flat=True))
    chosen = sorted((h for h in audit["hits"] if h["key"] in drafts and h["score"] >= JUDGE_THRESHOLD),
                    key=lambda h: -h["score"])
    lines = [f'{n}|{h["near_text"]}|{h["text"]}' for n, h in enumerate(chosen, 1)]
    (REPORTS / "repetition_pairs.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    stage5_checkpoint.write_json(REPORTS / "repetition_pairs_keys.json",
                                 {str(n): h["key"] for n, h in enumerate(chosen, 1)})
    print(f"{len(chosen)} pairs written to reports/repetition_pairs.txt")


def replace(commit: bool) -> None:
    """Verdict file lines: `n|D` (same idea, replace the second card) or `n|K` (keep)."""
    keys = json.loads((REPORTS / "repetition_pairs_keys.json").read_text(encoding="utf-8"))
    repeats = []
    for line in (REPORTS / "repetition_verdicts.txt").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) > 1 and cells[1].upper() == "D" and cells[0] in keys:
            repeats.append(keys[cells[0]])
    repeats = list(dict.fromkeys(repeats))
    print(f"confirmed repeats: {len(repeats)}")
    review_path = REPORTS / "stage5_16000_editorial.json"
    paths = [stage5_checkpoint.SHARDS / f"w06_{role}.jsonl" for role in stage5_checkpoint.ROLES]
    if not review_path.is_file():
        raise SystemExit("Wave 6 candidates have not been independently reviewed yet.")
    review = json.loads(review_path.read_text(encoding="utf-8"))
    if review.get("unresolved_flags") or review.get("batch_sha256") != {
            p.name: sha256(p.read_bytes()).hexdigest() for p in paths}:
        raise SystemExit("The wave 6 review is stale or has unresolved flags.")
    rejected_candidates = set(review.get("rejected_keys", []))

    used = set(QuestionTemplate.objects.values_list("canonical_key", flat=True))
    for done in LOGS.glob("replace_*.jsonl"):  # candidates already moved into an existing card
        used |= {json.loads(x)["candidate"] for x in done.read_text(encoding="utf-8").splitlines() if x.strip()}
    rows = [json.loads(x) for p in paths for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
    collide = {h["key"] for h in concepts.check(paths) if h["score"] >= JUDGE_THRESHOLD}
    pool = [r for r in rows if r["canonical_key"] not in used | collide | rejected_candidates]
    LOGS.mkdir(exist_ok=True)
    scratch = LOGS / "candidates.jsonl"
    scratch.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in pool), encoding="utf-8")
    bad = {f.get("key") for f in validate_and_import_authored_files([scratch], dry_run=True)["failures"]}
    pool = [r for r in pool if r["canonical_key"] not in bad]

    live = QuestionTemplate.objects.filter(provenance="agent").exclude(review_status=ReviewStatus.REJECTED)
    have = Counter(live.values_list("game_id", "maturity_bucket"))
    want: Counter = Counter()
    for (game, _), quota in QUOTA_MATRIX.items():
        for bucket, count in quota.items():
            want[(game, bucket)] += count

    swaps = []
    for key in repeats:
        old = QuestionTemplate.objects.get(canonical_key=key)
        if old.review_status != ReviewStatus.DRAFT:
            continue
        couples_pack = "5k" in str(old.content_pack)
        options = [r for r in pool if r["maturity_bucket"] == old.maturity_bucket
                   and (r.get("content_pack") == "adult_relationship_5k") == couples_pack]
        if not options:
            continue

        def need(row):
            cell = (row["game_id"], row["maturity_bucket"])
            return (want[cell] - have[cell]) / max(want[cell], 1)

        # Keep the same game and mood where possible; then help the game furthest below its share.
        best = max(options, key=lambda r: (r["game_id"] == old.game_id, r["primary_mood"] == old.primary_mood, need(r)))
        pool.remove(best)
        have[(best["game_id"], best["maturity_bucket"])] += 1
        have[(old.game_id, old.maturity_bucket)] -= 1
        swaps.append((old, best))

    print(f"replaceable from reviewed candidates {len(swaps)}; still waiting {len(repeats) - len(swaps)}; "
          f"unused candidates {len(pool)}")
    if not (commit and swaps):
        return
    backup()
    with transaction.atomic():
        entries = []
        for old, row in swaps:
            changes = {name: row[name] for name in CONTENT_FIELDS if name in row}
            changes["text"] = row["localizations"]["en"]
            changes["options"] = row.get("options", {}).get("en", [])
            entries.append({"key": old.canonical_key, "candidate": row["canonical_key"], "before": apply(old, changes)})
    log("replace", entries)
    print(f"committed {len(entries)} replacements under their existing IDs")


def rewrites(run: str, commit: bool) -> None:
    """Apply a compact.py rewrite run to the cards it names. Run only after its review."""
    import compact

    folder = stage5_checkpoint.ROOT / "batches" / run
    plan, unfixed = [], []
    for author in compact.AUTHORS:
        written = compact.read_lines(folder / f"{author}.txt")
        for slot in json.loads((folder / f"{author}.slots.json").read_text(encoding="utf-8")):
            template = QuestionTemplate.objects.get(canonical_key=slot["replaces"])
            if slot["n"] not in written or template.review_status != ReviewStatus.DRAFT:
                unfixed.append((slot["replaces"], "no line written or not a draft"))
                continue
            text, options = written[slot["n"]]
            changes = {"text": text, "options": options}
            left = problems_in(record_of(template, changes))
            if reading_report(text, options).level == "rewrite":
                left.append("not plain English")
            if left:
                unfixed.append((slot["replaces"], "; ".join(left)[:150]))
            else:
                plan.append((template, changes))
    print(f"{len(plan)} cards can be rewritten; {len(unfixed)} cannot")
    for key, why in unfixed:
        print(f"  {key}: {why}")
    if commit and plan:
        backup()
        with transaction.atomic():
            entries = [{"key": t.canonical_key, "after": c, "before": apply(t, c)} for t, c in plan]
        log("rewrites", entries)
        print(f"committed {len(entries)} rewrites")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    command, *flags = sys.argv[1:]
    commit_flag = "--commit" in flags
    if command == "safety":
        safety(commit_flag)
    elif command == "pairs":
        pairs()
    elif command == "replace":
        replace(commit_flag)
    elif command == "rewrites":
        rewrites(flags[0], commit_flag)
    else:
        raise SystemExit(__doc__)
