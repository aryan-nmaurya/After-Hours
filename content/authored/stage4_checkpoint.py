"""Validate and commit one complete Stage 4 checkpoint using the existing importer.

Run from backend with its Django Python environment. This tool processes
authored text only. It does not generate text, publish cards, or score feedback.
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
PLAN_PATH = ROOT / "stage4_plan.json"
MANIFEST_PATH = ROOT / "manifest.json"


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value) -> None:
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("total", type=int, choices=range(6000, 10001, 1000))
    parser.add_argument("--commit", action="store_true", help="Import a fully validated and reviewed checkpoint")
    args = parser.parse_args()

    plan = read_json(PLAN_PATH)
    checkpoint = plan["checkpoints"][str(args.total)]
    wave = checkpoint["wave"]
    paths = [
        (ROOT / "batches" / "stage4_10000" / f"{wave}_{role}.jsonl")
        for role in plan["specialists"]
    ]
    missing = [path.name for path in paths if not path.is_file()]
    if missing:
        raise SystemExit(f"Awaiting authored shards: {', '.join(missing)}")

    records = {}
    checksums = {}
    for path in paths:
        checksums[path.name] = sha256(path.read_bytes()).hexdigest()
        counts = Counter()
        for row in map(json.loads, path.read_text(encoding="utf-8").splitlines()):
            key = row["canonical_key"]
            if (
                key in records or not key.startswith(f"ag4_{wave}_") or row.get("pack_version") != "agent-s4"
                or set(row["localizations"]) != {"en"}
                or set(row.get("options", {})) - {"en"}
            ):
                raise SystemExit(f"Unexpected ID, language, or duplicate key in {path.name}: {key}")
            counts[f'{row.get("content_pack", "core_20k")}:{row["maturity_bucket"]}'] += 1
            records[key] = row
        if counts != plan["per_specialist_per_checkpoint"]:
            raise SystemExit(f"{path.name} allocation: {dict(counts)}")

    editorial_path = ROOT / "reports" / f"stage4_{args.total}_editorial.json"
    if args.commit:
        if not editorial_path.is_file():
            raise SystemExit("Independent editorial review is missing")
        review = read_json(editorial_path)
        if review.get("batch_sha256") != checksums or review.get("unresolved_flags"):
            raise SystemExit("Review is stale or contains unresolved flags")

    sys.path.insert(0, str(ROOT.parent.parent / "backend"))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "afterhours.settings")
    import django

    django.setup()
    from django.conf import settings
    from django.db import transaction
    from apps.content import validators
    from apps.content.models import QuestionLocalization, QuestionTemplate
    from apps.intelligence.agent_authoring import _build_manifest_payload, validate_and_import_authored_files
    from apps.intelligence.models import PlaytestFeedback

    if settings.GEMINI_STATIC_GENERATION_ENABLED:
        raise SystemExit("Paid generation must remain disabled for Stage 4.")
    # Cache only pure string normalization results for this process. The
    # existing importer still compares against every English library stem.
    for name in ("normalize_stem", "_tokenize_content", "_core_stemmed_tokens", "_strip_dedup_boilerplate"):
        setattr(validators, name, cache(getattr(validators, name)))

    def allocation() -> Counter:
        return Counter(
            f"{pack}:{bucket}" for pack, bucket in
            QuestionTemplate.objects.filter(provenance="agent", is_synthetic=False)
            .exclude(review_status__in=["rejected", "retired"]).values_list("content_pack", "maturity_bucket")
        )

    def ready(summary: dict) -> bool:
        return (
            summary["valid_ready_or_imported"] == len(records) == 1000
            and not summary["failures"]
            and summary["auto_approved"] == summary["external_api_calls"] == 0
        )

    def verify_live() -> None:
        if allocation() != checkpoint["target_by_allocation"]:
            raise RuntimeError("Live allocation differs from this checkpoint target.")
        live = QuestionLocalization.objects.filter(template__canonical_key__in=records, locale="en")
        if live.count() != len(records):
            raise RuntimeError("Live English row count differs from the source.")
        for loc in live.select_related("template").iterator():
            row = records[loc.template.canonical_key]
            if (
                loc.prompt_text != row["localizations"]["en"].strip() or loc.is_archived
                or loc.options_localized != row.get("options", {}).get("en", [])
                or loc.review_status != "draft" or loc.template.review_status != "draft"
                or loc.template.quality_score is not None
            ):
                raise RuntimeError(f"Live source or review mismatch: {loc.template.canonical_key}")

    out = ROOT / "reports" / f"stage4_{args.total}_validation.json"
    relative_paths = [Path(os.path.relpath(path)) for path in paths]
    expected_base = {
        key: target - len(paths) * plan["per_specialist_per_checkpoint"][key]
        for key, target in checkpoint["target_by_allocation"].items()
    }
    if args.commit and allocation() == checkpoint["target_by_allocation"] and out.is_file():
        summary = read_json(out)
        prior_hashes = {Path(row["batch_file"]).name: row["sha256"] for row in summary["batch_reports"]}
        if not ready(summary) or prior_hashes != checksums:
            raise SystemExit("Cannot recover this checkpoint from stale validation evidence.")
        verify_live()
        summary["recovered_verified_import"] = True
    else:
        if allocation() != expected_base:
            raise SystemExit(f"Expected live baseline {expected_base}; found {dict(allocation())}")
        summary = validate_and_import_authored_files(relative_paths, dry_run=True)
        write_json(out, summary)
        if not ready(summary):
            for failure in summary["failures"]:
                print(failure)
            raise SystemExit("Checkpoint has validation or deduplication findings.")
        if not args.commit:
            print(f"Validated 1,000 English drafts for {args.total:,}; no database writes.")
            return
        with transaction.atomic():
            if allocation() != expected_base:
                raise RuntimeError("Live baseline changed after validation.")
            summary = validate_and_import_authored_files(relative_paths)
            if not ready(summary):
                raise RuntimeError(f"Import changed after validation: {summary['failures'][:5]}")
            verify_live()
    summary["live_committed"] = True
    summary["human_feedback_count_at_checkpoint"] = PlaytestFeedback.objects.count()
    write_json(out, summary)
    manifest = read_json(MANIFEST_PATH)
    manifest.update(_build_manifest_payload(manifest_path=MANIFEST_PATH, batch_reports=summary["batch_reports"]))
    manifest["stage4_checkpoint"] = args.total
    write_json(MANIFEST_PATH, manifest)
    checkpoint.update({
        "state": "complete",
        "validation_report": f"reports/{out.name}",
        "editorial_report": f"reports/{editorial_path.name}",
        "feedback_count": summary["human_feedback_count_at_checkpoint"],
    })
    plan["verified_cumulative"] = args.total
    if args.total == 10000:
        plan["status"] = "complete_awaiting_stage5_approval"
    else:
        plan["checkpoints"][str(args.total + 1000)]["state"] = "authoring"
    write_json(PLAN_PATH, plan)
    print(f"Verified live checkpoint: {args.total:,} cumulative English master templates.")


if __name__ == "__main__":
    main()
