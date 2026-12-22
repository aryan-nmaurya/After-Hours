"""Read-only re-check of every imported card against today's import rules, plus coverage.

Changes nothing in the database. Writes reports/library_safety.json,
library_coverage.json and library_language.json (plain-English level of every card).

    python content/authored/library_audit.py
"""

from __future__ import annotations

from collections import Counter, defaultdict
import sys

import stage5_checkpoint

stage5_checkpoint.setup_django()

from pydantic import ValidationError  # noqa: E402

from apps.content.models import QuestionLocalization  # noqa: E402
from apps.content.quotas import QUOTA_MATRIX, total_quota_summary  # noqa: E402
from apps.content.readability import reading_report  # noqa: E402
from apps.intelligence.agent_authoring import (  # noqa: E402
    AuthoredTemplateRecord,
    _validate_record_deterministically,
)

FIELDS = [
    "canonical_key", "content_pack", "adult_category", "game_id", "prompt_kind", "maturity_bucket",
    "targeting_type", "min_eligible_pairs", "allowed_relationships", "prohibited_relationships",
    "physical_contact_type", "romantic_contact", "requires_mutual_willingness", "privacy_level",
    "group_size_min", "group_size_max", "primary_mood", "mood_tags", "intensity", "concept_family",
    "timer_hint_seconds",
]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rows = (QuestionLocalization.objects.filter(locale="en", is_archived=False)
            .exclude(template__review_status__in=["rejected", "retired"])
            .filter(template__is_synthetic=False)
            .select_related("template"))
    findings, reasons = [], Counter()
    language: list = []
    levels: Counter = Counter()
    causes: Counter = Counter()
    word_total = 0
    coverage: dict = defaultdict(Counter)
    total = 0
    for loc in rows.iterator(chunk_size=2000):
        t = loc.template
        total += 1
        data = {name: getattr(t, name) for name in FIELDS}
        data["concept_family"] = (data["concept_family"] or "unknown")[:48]
        data["adult_category"] = data["adult_category"] or ""
        data["content_pack"] = "adult_relationship_5k" if "5k" in str(data["content_pack"]) else "core_20k"
        data["localizations"] = {"en": loc.prompt_text}
        data["options"] = {"en": loc.options_localized or []}
        try:
            found = _validate_record_deterministically(AuthoredTemplateRecord.model_validate(data))
        except ValidationError as exc:
            found = [f"schema: {e['loc']} {e['msg']}" for e in exc.errors()]
        if found:
            findings.append({"key": t.canonical_key, "provenance": t.provenance, "review": t.review_status,
                             "bucket": t.maturity_bucket, "game": t.game_id, "text": loc.prompt_text,
                             "reasons": found})
            reasons.update(r[:90] for r in found)
        reading = reading_report(loc.prompt_text, loc.options_localized or [])
        levels[reading.level] += 1
        word_total += reading.words
        causes.update("hard words" if "hard word" in r else "long" if "words" in r else "reading grade"
                      for r in reading.reasons)
        if reading.level != "plain":
            language.append({"key": t.canonical_key, "level": reading.level, "words": reading.words,
                             "grade": reading.grade, "reasons": reading.reasons, "text": loc.prompt_text})
        pack = data["content_pack"]
        coverage["allocation"][f"{pack}:{t.maturity_bucket}"] += 1
        if pack == "core_20k":
            coverage["game_bucket"][f"{t.game_id}|{t.prompt_kind}|{t.maturity_bucket}"] += 1
        coverage["game"][t.game_id] += 1
        coverage["mood"][t.primary_mood] += 1
        coverage["targeting"][t.targeting_type] += 1
        coverage["intensity"][str(t.intensity)] += 1
        coverage["provenance"][t.provenance] += 1
        for rel in t.allowed_relationships or ["any"]:
            coverage["relationship"][rel] += 1

    matrix = {}
    for (game, kind), quota in QUOTA_MATRIX.items():
        for bucket, want in quota.items():
            have = coverage["game_bucket"][f"{game}|{kind}|{bucket}"]
            matrix[f"{game}|{kind}|{bucket}"] = {"have": have, "target": want, "gap": want - have}
    stage5_checkpoint.write_json(stage5_checkpoint.REPORTS / "library_safety.json",
                                 {"checked": total, "flagged": len(findings), "by_reason": reasons.most_common(),
                                  "findings": findings})
    stage5_checkpoint.write_json(
        stage5_checkpoint.REPORTS / "library_coverage.json",
        {"cards": total, "target": total_quota_summary()["combined"]["total"], "core_game_matrix": matrix,
         **{k: dict(v.most_common()) for k, v in coverage.items()}})
    stage5_checkpoint.write_json(stage5_checkpoint.REPORTS / "library_language.json",
                                 {"checked": total, "levels": dict(levels), "causes": dict(causes),
                                  "mean_words": round(word_total / max(total, 1), 1), "cards": language})
    print(f"plain English: {dict(levels)}; causes {dict(causes)}; mean words {word_total / max(total, 1):.1f}")
    print(f"checked {total:,}; flagged {len(findings):,}")
    for reason, count in reasons.most_common(12):
        print(f"  {count:5d}  {reason}")
    print("allocation", dict(coverage["allocation"]))
    print("provenance", dict(coverage["provenance"]))
    over = sorted(matrix.items(), key=lambda kv: kv[1]["gap"])
    print("most over target:", [(k, -v["gap"]) for k, v in over[:8]])
    print("most under target:", [(k, v["gap"]) for k, v in over[::-1][:8]])
    print("core cells off target:", sum(v["gap"] != 0 for v in matrix.values()), "of", len(matrix),
          "| cards that would need to move:", sum(v["gap"] for v in matrix.values() if v["gap"] > 0))
    for name in ("mood", "targeting", "intensity", "relationship"):
        print(name, dict(coverage[name].most_common()))


if __name__ == "__main__":
    main()
