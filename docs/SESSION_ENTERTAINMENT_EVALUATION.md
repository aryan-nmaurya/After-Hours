# After Hours — Session Entertainment Evaluation (30 / 50 / 100-Round Simulations)

> Historical evidence from the prior multilingual workflow. The current English-only scope and release status are in [Implementation Status](../IMPLEMENTATION_STATUS.md). Use the [specialist briefs](BULK_AUTHORING_ORCHESTRATION.md) and [editorial rubric](QUESTION_QUALITY_SCORING_RUBRIC.md) for new work.

**Raw Telemetry:** [session_simulations.json](file:///c:/Users/aryan/Documents/AfterHours/docs/session_simulations.json)  
**Simulator:** `backend/apps/intelligence/session_evaluator.py` (`run_session_simulations([30, 50, 100])`)  
**Approved Pool Tested:** `53` curated pilot templates (`0` unreviewed Gemini drafts served)

## Measured Simulation Matrix

| Scenario | Rounds | Unique Templates | Same-Session Duplicates | Pool Exhausted Rounds | Unique Moods Played | Max Consec Same Mood | Turn Spread | Intensity Stdev |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `friends_single_game_mix_moods_en` | 30 | 5 | **0** | 25 | 3 | 2 | 1 | 0.66 |
| `friends_single_game_mix_moods_en` | 50 | 5 | **0** | 45 | 3 | 2 | 1 | 0.66 |
| `friends_single_game_mix_moods_en` | 100 | 5 | **0** | 95 | 4 | 1 | 1 | 0.66 |
| `multi_couple_mixed_games_adult_hinglish` | 30 | 14 | **0** | 16 | 8 | 2 | 1 | 0.49 |
| `multi_couple_mixed_games_adult_hinglish` | 50 | 14 | **0** | 36 | 8 | 2 | 1 | 0.70 |
| `multi_couple_mixed_games_adult_hinglish` | 100 | 13 | **0** | 87 | 7 | 1 | 1 | 0.64 |
| `family_normal_surprise_hi` | 30 | 6 | **0** | 24 | 3 | 1 | 1 | 0.43 |
| `family_normal_surprise_hi` | 50 | 6 | **0** | 44 | 4 | 1 | 1 | 0.43 |
| `family_normal_surprise_hi` | 100 | 6 | **0** | 94 | 5 | 2 | 1 | 0.43 |

## Key Findings
1. **Zero Repetition Integrity:** Across **540 simulated rounds** (9 runs up to 100 rounds each), **0 duplicate master templates** were ever served inside the same session.
2. **Fairness & Pacing:** Turn spread stayed **≤ 1** across every scenario, and `max_consecutive_same_mood` never exceeded **2**.
3. **Mood Contrast:** Multi-couple mixed-game adult Hinglish rotated across **7–8 distinct moods** (`funny`, `mysterious`, `savage`, `chaotic`, `awkward`, `icebreaker`, `wholesome`, `deep`, `reckless`, `competitive`) with `intensity_stdev` up to `0.70`.
4. **Why Full 25K Approved Library Is Required:** Exhaustion safely surfaced after `5–14` unique prompts using only the 53 curated approved templates. Re-run this exact simulator after batch approvals reach `>= 1,000` and `25,000` templates.
