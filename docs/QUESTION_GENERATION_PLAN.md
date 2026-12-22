# After Hours — Question Generation Plan (Direct Agent-Based Authoring: `25,000` Unique / `50,000` Localized)

> **2026-12-22:** the target is now 15,000 English templates and bulk authoring is stopped. The numbers below are history. See [Implementation Status](../IMPLEMENTATION_STATUS.md).

> Historical evidence from the prior multilingual workflow. The current English-only scope and release status are in [Implementation Status](../IMPLEMENTATION_STATUS.md). Use the [specialist briefs](BULK_AUTHORING_ORCHESTRATION.md) and [editorial rubric](QUESTION_QUALITY_SCORING_RUBRIC.md) for new work.

## 1. Active Strategy Change
- **Primary Strategy:** **Direct Agent-Based Content Authoring** (`STATIC_GENERATION_MODE=direct_agent`, **`$0.00` external API cost**).
- **Gemini API:** **Disabled** for static content generation (`GEMINI_STATIC_GENERATION_ENABLED=false` by default; `POST /api/v1/admin/generation-jobs/` returns `409 Conflict`). Gateway, budget ledger, and circuit breaker remain preserved solely as an optional future expansion capability.
- **Active Locales:** English (`en`) & natural urban Hinglish (`hinglish`) only (`474` legacy `hi` DB rows archived safely, `0` active).

## 2. Reusable Pipeline & Persistent Progress
- **Authoring Layout:** `content/authored/batches/<batch_name>/*.jsonl` (organized in batches of **50–100 master templates** by content allocation, game, mood, relationship, and concept family).
- **Persistent Manifest:** [manifest.json](file:///c:/Users/aryan/Documents/AfterHours/content/authored/manifest.json) tracks SHA-256 checksums, valid/duplicate/rejected counts, exact coverage across allocations/games/moods/targeting/intensity, and remaining quotas across sessions.
- **Deterministic Validation & Import (`import_authored_jsonl`):** Reuses `AuthoredTemplateRecord` (Pydantic), `validate_placeholders`, `validate_game_format`, `screen_template_content`, `MOOD_GAME_COMPATIBILITY`, Devanagari rejection, EN↔Hinglish placeholder/option parity, and global exact + semantic SimHash/Jaccard deduplication across the entire DB.
- **Governance:** Imported items always enter `provenance="agent"`, `review_status="draft"`, `lifecycle_state="human_review_pending"`, **`quality_score=None`** (no fabricated self-scores, **zero auto-approvals**).

## 3. Initial Benchmark Status (`benchmark_130`)
- **`130` master templates (`260` localized entries, `10` per mood × `13` moods):** Validated **`130/130`** (`0` duplicates, `0` rejected, `0` auto-approved, `0` external API calls).
- **Independent Editorial Critic Pass Completed** (fresh `research` subagent) + `v1.1` polish applied (14 clichés/teen-safety items replaced, `spi_03` HI opt-out restored, Hinglish gender-neutralization & grammar fixes).
- **Full Benchmark for User Review:** [AGENT_CONTENT_BENCHMARK_130.md](file:///c:/Users/aryan/Documents/AfterHours/AGENT_CONTENT_BENCHMARK_130.md).

## 4. Bulk 25,000-Template Execution Plan (Pending Benchmark Approval)
Do **not** begin bulk generation until the user approves `benchmark_130`. Once approved, generate in resumable 50–100-template batches:
1. **`core_20k:normal` (`4,000` templates / `8,000` loc):** `40–80` batches across all 12 games and family-safe moods.
2. **`core_20k:teen` (`8,000` templates / `16,000` loc):** `80–160` batches across college/teen banter, rivalry, nostalgia, icebreakers.
3. **`core_20k:adult` (`8,000` templates / `16,000` loc):** `80–160` batches across `ADULT_8K_CATEGORY_BREAKDOWN` (bold personal, flirting, dating, couples, funny adult, multi-couple, deep intimate, awkward confessions).
4. **`adult_relationship_5k` (`5,000` templates / `10,000` loc):** `50–100` batches across `EXPANSION_5K_QUOTAS` (`MULTI_PAIR`, `COUPLE_VS_COUPLE`, confirmed-partner voluntary kissing/romantic dares, compatibility, mixed-group).
5. **Mandatory Scale Quality Rules (from Critic Pass):** Hard cliché banlist, cap hedge filler words (`quietly`, `harmless`, `tiny`, `secretly`), gender-neutral Hinglish default, consistent `timer_hint_seconds`, independent editorial review pass per phase, and human review/playtest calibration before marking `approved` / `published`.
