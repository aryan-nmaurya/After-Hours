# After Hours — Implementation Status

**Product Name:** After Hours  
**Last Updated:** 2026-12-22  
**Primary Content Strategy:** **Direct Agent-Based Authoring (`direct_agent`, `$0.00` external API calls)** — Gemini preserved strictly as optional future expansion (`GEMINI_STATIC_GENERATION_ENABLED=false`).  
**Active Language:** **English (`en`) ONLY** — target **`15,000` unique English master templates** (revised from `25,000` on 2026-12-22) (`0` Hindi / `0` Hinglish rows in live DB; verified pre-migration backup intact).

## Production Milestones (Controlled Bulk Authoring)
| Milestone | Target | Current Authored (`draft` / `human_review_pending`) | Human-Approved | Status |
|---|---:|---:|---:|---|
| **Stage 1** | `500` | `502` | `0` | COMPLETE ([STAGE_1_500_REPORT.md](file:///c:/Users/aryan/Documents/AfterHours/STAGE_1_500_REPORT.md)) |
| **Stage 2** | `2,500` | `2,500` | `0` | COMPLETE ([STAGE_2_2500_REPORT.md](file:///c:/Users/aryan/Documents/AfterHours/STAGE_2_2500_REPORT.md)) |
| **Stage 3** | `5,000` | `5,000` | `0` | COMPLETE ([STAGE_3_EDITORIAL_REVIEW.md](file:///c:/Users/aryan/Documents/AfterHours/docs/STAGE_3_EDITORIAL_REVIEW.md)) |
| **Stage 4** | `10,000` | **`10,000`** | `0` | **COMPLETE — Awaiting approval for Stage 5** ([STAGE_4_10000_REPORT.md](file:///c:/Users/aryan/Documents/AfterHours/STAGE_4_10000_REPORT.md)) |
| Stage 5 (final) | `15,000` | **`15,000`** | `0` | Authoring complete and stopped; repair and review phase |

## Current state (2026-12-22)
The target was revised from `25,000` to **`15,000`**. Sections further down describe Stage 4 and are history.

| Area | State |
|---|---|
| **Rebuild** | Approved 2026-12-22, **in progress**: `3,076` of `15,000` cards staged and model-reviewed in `content/staging` (`456` more await review). Live database unchanged. Run `content/authored/library.py status`. Earlier [plan](CONTENT_REFINEMENT_PLAN.md) is history. |
| **Drafts** | `15,000` agent drafts in the four target allocations. `0` auto-approved, `0` quality scores. |
| **Approved (playable) cards** | `47` curated. `6` reworded curated cards are back in draft, awaiting re-approval. |
| **Safety and eligibility** | `0` flags. The engine now withholds romantic, flirting and contact cards from rooms with recorded family members; new import rules cover reading level and phone content. |
| **Conceptual repetition** | `1,660` confirmed repeats (model judge); weaker matches not judged. `221` can be replaced from wave 6 now. |
| **Quality** | 390-card mood sample: `35%` strong, `52%` rewrite, `13%` replace (one model judge). No human playtest yet. |
| **Plain English** | Mandatory. Screen: `3,468` plain, `6,994` borderline, `4,592` need rewriting. |
| **Authoring methods** | Slot-and-twist workflow rejected ([benchmark](docs/AUTHORING_WORKFLOW_BENCHMARK.md)). Rewrite method tested on `90` cards: fun `4.2` to `6.2`. |
| **Playtest** | Sheets for four group types in [docs/playtest](docs/playtest/README.md). Not yet run. |
| **Blocked** | PostgreSQL 16 + Redis load testing (no Docker engine on this host); VPS hosting. |

## Stage 4 Allocation Breakdown (`10,000` Unique English Master Templates)
- `core_20k:normal`: **`1,600` / `4,000`** (`40.0%`)
- `core_20k:teen`: **`3,200` / `8,000`** (`40.0%`)
- `core_20k:adult`: **`3,200` / `8,000`** (`40.0%`)
- `adult_relationship_5k:adult`: **`2,000` / `5,000`** (`40.0%`)
- Total DB templates: `10,474` (`10,000` agent drafts + `53` curated approved + `3` legacy Gemini drafts + `418` rejected Gemini audit rows). Non-English localization rows: **`0`**.

## Release Gate Classification
| Status Category | Scope & Exact Observed Evidence |
|---|---|
| **Implemented & Locally Tested** | **English-Only App + 12 Games + Relationship/Multi-Couple Engine + Entertainment-Aware Retrieval + Mood Orchestration + CVC Structured UI + Restricted Draft Review & Playtest Studio:** Backend `ruff check .` (`0` errors), `pytest -v` (**`68 passed, 12 warnings in 12.55s`**). Frontend `tsc --noEmit` (`0` errors), Vitest (**`6/6` passed**). |
| **Completed Stage 4 Bulk Authoring (`10,000` English Drafts)** | Checkpoints `6,000`, `7,000`, `8,000`, `9,000`, and `10,000` validated & sequentially imported into DB and [manifest.json](file:///c:/Users/aryan/Documents/AfterHours/content/authored/manifest.json) (`$0.00` external API calls, `0` auto-approved, `0` non-null `quality_score`). Full `10,000` safety scan hardened `355` adult romantic/spicy/5K `prohibited_relationships` + `98` `allowed_relationships` (`0` remaining violations). Blind editorial audit of `123` Stage 4 cards (`27` contact + `96` stratified) drove `58` live atomic fixes (countdown removed, `MULTI_PAIR` consent clarified, hug durations softened, `50` `five_second_rule` timers normalized to `5s`, `2` `rapid_fire` timers aligned, typo fixed). |
| **Human Playtesting** | Restricted Draft Review & Playtest Studio (`/admin`) is operational. Live DB has **`0`** human feedback responses yet — zero fabricated enjoyment scores. |
| **Blocked — Docker / PostgreSQL 16 + Redis 7** | Docker Desktop Linux Engine unavailable on this headless Windows host; live Postgres `EXPLAIN (ANALYZE, BUFFERS)` and container-capped `4 GB / 8 GB` sustained load benchmarks remain blocked. |
| **Pending Approval / User Decisions** | Review [STAGE_4_10000_REPORT.md](file:///c:/Users/aryan/Documents/AfterHours/STAGE_4_10000_REPORT.md) and authorize Stage 5 (`25,000`) with tightened `I4–I5` / `spicy` calibration; real group playtesting via `/admin`; VPS hosting & Cloudflare setup. |
