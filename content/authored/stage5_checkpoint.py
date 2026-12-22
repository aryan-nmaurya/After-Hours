"""Validate, review-gate and import one Stage 5 wave (1,000 English drafts).

Usage (any working directory, backend virtualenv Python):
    python content/authored/stage5_checkpoint.py 15000            # dry run + advisory scan
    python content/authored/stage5_checkpoint.py 15000 --commit   # needs the editorial report
    python content/authored/stage5_checkpoint.py 16000 --shard comedy   # one author's self-check

Every guard of the existing importer is used unchanged. This tool generates no
text, approves nothing and calls no external service. It is safe to re-run: a
committed checkpoint is detected from the live database and not imported twice.
"""

from __future__ import annotations

import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT.parent.parent / "backend"
PLAN_PATH = ROOT / "stage5_plan.json"
MANIFEST_PATH = ROOT / "manifest.json"
SHARDS = ROOT / "batches" / "stage5_25000"
REPORTS = ROOT / "reports"
ROLES = ["comedy", "thrill", "relationships", "social", "mechanics"]
PER_SHARD = {
    "core_20k:normal": 32,
    "core_20k:teen": 64,
    "core_20k:adult": 64,
    "adult_relationship_5k:adult": 40,
}
ADVISORY_OVERLAP = 0.42  # looser than the import guard; for the reviewer
TARGET = 15000  # final library size (revised 2026-12-22); later waves are replacement candidates only


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value) -> None:
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def load_wave(wave: str):
    paths = [SHARDS / f"{wave}_{role}.jsonl" for role in ROLES]
    missing = [p.name for p in paths if not p.is_file()]
    if missing:
        raise SystemExit(f"Awaiting authored shards: {', '.join(missing)}")
    records, checksums, problems = {}, {}, []
    for path in paths:
        checksums[path.name] = sha256(path.read_bytes()).hexdigest()
        counts = Counter()
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            try:
                row = json.loads(line)
                key = row["canonical_key"]
                if key in records or not key.startswith(f"ag5_{wave}_"):
                    problems.append(f"{path.name}:{number} bad or repeated key {key}")
                if row.get("pack_version") != "agent-s5" or set(row["localizations"]) != {"en"}:
                    problems.append(f"{path.name}:{number} {key} wrong pack_version or locale")
                counts[f'{row.get("content_pack", "core_20k")}:{row["maturity_bucket"]}'] += 1
                records[key] = row
            except (ValueError, KeyError) as exc:
                problems.append(f"{path.name}:{number} unreadable: {exc}")
        if counts != PER_SHARD:
            problems.append(f"{path.name} allocation is {dict(counts)}, expected {PER_SHARD}")
    return paths, records, checksums, problems


def setup_django():
    sys.path.insert(0, str(BACKEND))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "afterhours.settings")
    os.chdir(BACKEND)
    import django

    django.setup()
    from django.conf import settings
    from apps.content import validators

    if settings.GEMINI_STATIC_GENERATION_ENABLED:
        raise SystemExit("Paid generation must remain disabled.")
    # Cache pure string normalisation only; every comparison still happens.
    for name in ("normalize_stem", "_tokenize_content", "_core_stemmed_tokens", "_strip_dedup_boilerplate"):
        setattr(validators, name, cache(getattr(validators, name)))
    return validators


def check_shard(wave: str, role: str) -> None:
    path = SHARDS / f"{wave}_{role}.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    validators = setup_django()
    from apps.content.models import QuestionLocalization
    from apps.intelligence.agent_authoring import validate_and_import_authored_files

    summary = validate_and_import_authored_files([path], dry_run=True)
    for f in summary["failures"]:
        print(f"line {f['line']} {f.get('key', '')} [{f['kind']}] {f['reasons']}")
    counts = Counter(f'{r.get("content_pack", "core_20k")}:{r["maturity_bucket"]}' for r in rows)
    print(f"rows={len(rows)} valid={summary['valid_ready_or_imported']} findings={len(summary['failures'])}")
    if counts != PER_SHARD:
        print(f"ALLOCATION MISMATCH: {dict(counts)}; expected {PER_SHARD}")
    bad = [r["canonical_key"] for r in rows if not r["canonical_key"].startswith(f"ag5_{wave}_")
           or r.get("pack_version") != "agent-s5"]
    if bad:
        print(f"WRONG KEY OR PACK VERSION: {bad[:10]}")
    advisory({r["canonical_key"]: r for r in rows}, validators, QuestionLocalization, f"{wave}_{role}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("total", type=int, choices=range(15000, 25001, 1000))
    parser.add_argument("--commit", action="store_true")
    parser.add_argument("--shard", choices=ROLES)
    args = parser.parse_args()

    if args.commit and args.total > TARGET:
        raise SystemExit(f"The library target is {TARGET:,}; extra waves are replacement candidates and are not imported.")
    wave = f"w{(args.total - 10000) // 1000:02d}"
    if args.shard:
        if args.commit:
            raise SystemExit("--shard is a read-only check.")
        check_shard(wave, args.shard)
        return
    paths, records, checksums, problems = load_wave(wave)
    if problems:
        print("\n".join(problems[:60]))
        raise SystemExit(f"{len(problems)} shard problems; fix before validating.")

    editorial_path = REPORTS / f"stage5_{args.total}_editorial.json"
    if args.commit:
        if not editorial_path.is_file():
            raise SystemExit("Independent editorial review is missing")
        review = read_json(editorial_path)
        if review.get("batch_sha256") != checksums or review.get("unresolved_flags"):
            raise SystemExit("Review is stale or contains unresolved flags")

    validators = setup_django()
    from django.db import transaction
    from apps.content.models import QuestionLocalization, QuestionTemplate
    from apps.intelligence.agent_authoring import _build_manifest_payload, validate_and_import_authored_files

    def allocation() -> Counter:
        return Counter(
            f"{pack}:{bucket}" for pack, bucket in
            QuestionTemplate.objects.filter(provenance="agent", is_synthetic=False)
            .exclude(review_status__in=["rejected", "retired"])
            .values_list("content_pack", "maturity_bucket")
        )

    waves = (args.total - 10000) // 1000
    scale = {key: value * len(ROLES) for key, value in PER_SHARD.items()}
    stage4 = {"core_20k:normal": 1600, "core_20k:teen": 3200, "core_20k:adult": 3200,
              "adult_relationship_5k:adult": 2000}
    target = Counter({key: stage4[key] + waves * scale[key] for key in stage4})
    base = Counter({key: target[key] - scale[key] for key in target})
    out = REPORTS / f"checkpoint_s5_{wave}_{args.total}.json"
    live_keys = set(QuestionTemplate.objects.filter(canonical_key__in=records).values_list("canonical_key", flat=True))

    if len(live_keys) == len(records):
        print(f"{args.total:,} is already in the database; refreshing manifest and plan.")
        summary = read_json(out) if out.is_file() else None
        if not summary or summary.get("dry_run"):
            raise SystemExit("Rows are live but the commit report is missing; inspect before continuing.")
    else:
        if live_keys:
            raise SystemExit(f"Partial import detected: {len(live_keys)} of {len(records)} keys are live.")
        if allocation() != base:
            raise SystemExit(f"Expected baseline {dict(base)}; found {dict(allocation())}")
        summary = validate_and_import_authored_files(paths, dry_run=True)
        write_json(REPORTS / f"dryrun_s5_{wave}.json", summary)
        clean = summary["valid_ready_or_imported"] == len(records) == 1000 and not summary["failures"]
        if not clean:
            for f in summary["failures"]:
                print(f"{f['file']}:{f['line']} {f.get('key', '')} [{f['kind']}] {f['reasons']}")
            raise SystemExit(f"{len(summary['failures'])} validation or duplicate findings.")
        if not args.commit:
            advisory(records, validators, QuestionLocalization, wave)
            print(f"Validated 1,000 drafts for {args.total:,}; no database writes.")
            return
        with transaction.atomic():
            summary = validate_and_import_authored_files(paths)
            if summary["valid_ready_or_imported"] != 1000 or summary["failures"]:
                raise RuntimeError(f"Import differs from dry run: {summary['failures'][:5]}")
            if allocation() != target:
                raise RuntimeError("Live allocation differs from the checkpoint target.")
        write_json(out, summary)

    manifest = read_json(MANIFEST_PATH)
    manifest.update(_build_manifest_payload(manifest_path=MANIFEST_PATH, batch_reports=summary["batch_reports"]))
    write_json(MANIFEST_PATH, manifest)
    plan = read_json(PLAN_PATH)
    total = sum(allocation().values())
    plan["verified_cumulative"] = total
    plan["remaining_total"] = TARGET - total
    plan["remaining_by_allocation"] = {k: v - allocation()[k] for k, v in plan["target_by_allocation"].items()}
    plan["live_by_allocation"] = dict(allocation())
    plan["latest_verified_report"] = f"reports/{out.name}"
    for name, milestone in plan["milestones"].items():
        if int(name) <= TARGET:
            milestone["state"] = "complete" if total >= int(name) else "in_progress"
    if total >= TARGET:
        plan["status"] = "complete_awaiting_human_review"
    write_json(PLAN_PATH, plan)
    print(f"Verified live checkpoint: {total:,} agent drafts, 0 auto-approved.")


def advisory(records, validators, QuestionLocalization, wave: str) -> None:
    """List near-miss concept overlaps below the import threshold for the reviewer."""
    def stems(text):
        return frozenset(validators._core_stemmed_tokens(text))

    pool = [(stems(t), t, k) for t, k in QuestionLocalization.objects.filter(locale="en", is_archived=False)
            .values_list("prompt_text", "template__canonical_key")]
    found = []
    for key, row in records.items():
        text = row["localizations"]["en"]
        mine = stems(text)
        if len(mine) >= 4:
            best = max(
                ((len(mine & other) / len(mine | other), t, k) for other, t, k in pool if len(other) >= 4),
                default=(0.0, "", ""),
            )
            if best[0] >= ADVISORY_OVERLAP:
                found.append({"key": key, "text": text, "overlap": round(best[0], 2),
                              "near_key": best[2], "near_text": best[1]})
        pool.append((mine, text, key))
    write_json(REPORTS / f"advisory_s5_{wave}.json", found)
    print(f"Advisory: {len(found)} cards share concept wording with another card (see reports/advisory_s5_{wave}.json).")


if __name__ == "__main__":
    main()
