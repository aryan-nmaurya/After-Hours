# After Hours — Content Intelligence Architecture

> Historical evidence from the prior multilingual workflow. The current English-only scope and release status are in [Implementation Status](../IMPLEMENTATION_STATUS.md). Use the [specialist briefs](BULK_AUTHORING_ORCHESTRATION.md) and [editorial rubric](QUESTION_QUALITY_SCORING_RUBRIC.md) for new work.

## 1. Purpose
The Content Intelligence Engine (`backend/apps/intelligence/`) separates offline/admin content creation and quality assurance from live gameplay retrieval. Live gameplay uses PostgreSQL + Redis + deterministic `QuestionRetrievalEngine` + `MoodOrchestrationEngine` with **zero Gemini API calls** during ordinary rounds.

## 2. 14-Stage Generation & QA Pipeline (`critic_pipeline.py`)
1. **Content Coverage Planning:** Targets `25,000` unique templates (`4K` Normal, `8K` Teen, `8K` Original Adult, `5K` Adult Relationship Expansion) × `2` active locales (`50,000` entries: `en`, `hinglish`) across 12 games, 13 moods, and 7 targeting types.
2. **Creative Concept Generation (`generate_concepts`):** Plans diverse premises across 26+ concept families (`CREATIVE_CONCEPT_TAXONOMY`), explicitly avoiding stale `opening_pattern` stems.
3. **Structured Question Generation (`generate_batch_from_concepts`):** Generates Pydantic-validated `GeneratedPromptItem` pairs (`en`, `hinglish`) with mood, intensity, relationship, and targeting metadata.
4. **Deterministic Schema, Placeholder & Game-Format Validation (`validate_placeholders`, `validate_game_format`):** Rejects markup, unapproved `{...}` variables, and prompts that drift across game mechanics (e.g., acting dares inside `this_or_that`, `hot_seat`, or `five_second_rule`).
5. **Age, Relationship & Safety Validation (`screen_template_content`):** Enforces maturity caps, prohibits minor/relative romantic content, rejects partner-swapping, checks `reckless`/`savage` bounds, and validates placeholder ↔ `targeting_type` parity.
6. **Exact & Cross-Language Semantic Deduplication (`pipeline.py`):** Checks SHA-256 `canonical_hash`, SimHash Hamming distance, and lexical Jaccard similarity independently across `en` and `hinglish`.
7. **Independent AI Quality Evaluation (`evaluate_independent`):** Scores 15 dimensions (`1..10`) without access to generator reasoning.
8. **Adversarial Critic Evaluation (`evaluate_adversarial`):** Actively hunts party-killer flaws (`sounds_ai_generated`, `is_predictable`, `awkward_for_wrong_reasons`, `practical_to_perform`) returning `accept | revise | discard`.
9. **Targeted Question Improvement (`revise_batch`):** Polishes promising `min_dim >= 7.0` non-discarded items in a single targeted pass; weak concepts (`discard`) are rejected cleanly rather than endlessly rewritten.
10. **Localization & Cultural Adaptation:** Conversational English and everyday urban Hinglish preserving humor and intent (standalone Hindi removed and archived).
11. **Localization Quality Evaluation (`evaluate_localizations`):** Scores EN and Hinglish naturalness independently (`1..10`) and checks meaning/humor preservation.
12. **Final Eligibility & Re-Evaluation:** Re-scores edited candidates under all 15 dimensions + safety + dedup gates.
13. **Human Review & Playtesting (`AdminStudioPage`, `PlaytestFeedbackView`):** Passed items enter `human_review_pending` (`ReviewStatus.DRAFT`); anonymous playtest telemetry calibrates automated scores.
14. **Approval & Publication:** Only reviewer-approved items enter `ReviewStatus.APPROVED` / `published` retrieval pools.
