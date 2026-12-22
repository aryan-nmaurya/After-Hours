# After Hours — Centralized Question Retrieval Engine

## 1. Purpose
Shared deterministic `QuestionRetrievalEngine` serving all 12 game engines across the **15,000-template English** library (active English only) without runtime Gemini API calls or `ORDER BY RANDOM()` full-table scans.

## 2. 15-Step Deterministic Selection Pipeline
1. Identify `game_id` (and optional `prompt_kind`).
2. Identify active `SessionPlayer` participants and live safety snapshots.
3. Determine valid `targeting_types` for current group composition (`INDIVIDUAL`, `PAIR`, `MULTI_PAIR`, `SUBGROUP`, `ALL_PLAYERS`, `TEAM`, `COUPLE_VS_COUPLE`).
4. Resolve pairwise relationships (`resolve_pair_from_map`) and extract mutually confirmed couples (`partners`/`spouses`, non-prohibited).
5. Filter by age ceiling (`minimum_age <= min_age`, `maximum_age_if_applicable`, `maturity_bucket`).
6. Filter by relationship compatibility (`allowed_relationships` / `prohibited_relationships` / `min_eligible_pairs`).
7. Filter by private participant boundaries (`excluded_topics`, `max_intensity`, `declined_contact_types` — never exposing whose boundary filtered a card).
8. Filter by `group_size_min <= N <= group_size_max` and `min_eligible_pairs`.
9. Exclude all `template_id` and `semantic_cluster_id` values in the session exposure registry and declined template set.
10. Apply `MoodOrchestrationEngine` (`single`, `mix`, or `surprise`) cooldowns, contrast transitions, and non-linear wave intensity target (`1..5`, never exceeding maturity or boundary caps).
11. Apply individual `turn_count`, `targeted_count`, and per-couple `couple_exposure_counts` fairness.
12. Draw from the session candidate pool / 10–20 item upcoming buffer, or bounded DB candidate slice (`<= 250` rows).
13. Resolve dynamic placeholders (`{player_name}`, `{partner_name}`, `{friend_name}`, `{sibling_name}`, `{couple_1_player_1}`, `{couple_1_player_2}`, `{couple_2_player_1}`, `{couple_2_player_2}`, `{selected_subgroup}`) against verified eligible participants only.
14. Validate that no unresolved `{...}` placeholders or unsafe HTML markup remain.
15. Atomically commit `GameRound` + `QuestionExposure` in PostgreSQL and update Redis exposure sets.

## 3. Exhaustion Ladder (Zero Same-Session Repetition)
If the initial pool is empty:
1. Broaden soft mood/topic filters.
2. Broaden soft intensity (never above allowed ceiling).
3. Query full approved library outside initial cached slice.
4. Allow historically exposed templates (still **excluding** all same-session templates/clusters).
5. Enqueue background Gemini replenishment job if configured.
6. Suggest switching to another eligible game or declare pool exhausted.
