from __future__ import annotations

import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from apps.intelligence.agent_authoring import validate_and_import_authored_files


class Command(BaseCommand):
    help = (
        "Validate and import direct agent-authored JSONL question batches (English only) "
        "into DRAFT / human_review_pending with zero external API calls."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "inputs",
            nargs="+",
            help="One or more JSONL files or directories containing *.jsonl batch files.",
        )
        parser.add_argument("--dry-run", action="store_true", help="Validate only; do not write to DB or manifest.")
        parser.add_argument(
            "--manifest",
            default="../content/authored/manifest.json",
            help="Path to persistent progress manifest JSON.",
        )
        parser.add_argument(
            "--report-json",
            default="",
            help="Optional path to write detailed validation report JSON.",
        )

    def handle(self, *args, **options):
        files: list[Path] = []
        for raw in options["inputs"]:
            p = Path(raw)
            if not p.exists():
                raise CommandError(f"Path not found: {p}")
            if p.is_dir():
                files.extend(sorted(p.rglob("*.jsonl")))
            else:
                files.append(p)
        if not files:
            raise CommandError("No JSONL batch files found.")

        manifest_path = Path(options["manifest"]) if options["manifest"] else None
        summary = validate_and_import_authored_files(
            files,
            dry_run=bool(options["dry_run"]),
            manifest_path=manifest_path,
        )
        if options["report_json"]:
            out = Path(options["report_json"])
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

        self.stdout.write(
            json.dumps(
                {
                    k: v
                    for k, v in summary.items()
                    if k not in {"batch_reports", "failures"}
                },
                indent=2,
            )
        )
        if summary["failures"]:
            self.stdout.write(f"Failures ({len(summary['failures'])}):")
            for f in summary["failures"][:25]:
                self.stdout.write(f"  - {f['file']}:{f['line']} [{f['kind']}] {f.get('key', '')}: {f['reasons']}")
