# After Hours — Content Coverage Report (`en` + `hinglish` Only)

> Historical evidence from the prior multilingual workflow. The current English-only scope and release status are in [Implementation Status](../IMPLEMENTATION_STATUS.md). Use the [specialist briefs](BULK_AUTHORING_ORCHESTRATION.md) and [editorial rubric](QUESTION_QUALITY_SCORING_RUBRIC.md) for new work.

## 1. Production Approved Library (Release Gate Basis)
| Allocation | Target Unique | Target Localized (`×2`: `en`, `hinglish`) | Approved Production Today | Remaining |
|---|---:|---:|---:|---:|
| Core Normal | 4,000 | 8,000 | Curated pilot only (`53` total across all buckets) | ~4,000 |
| Core Teen | 8,000 | 16,000 | Curated pilot only | ~8,000 |
| Core Original Adult (18+) | 8,000 | 16,000 | Curated pilot only | ~8,000 |
| Adult Relationship Expansion | 5,000 | 10,000 | Curated pilot only | ~5,000 |
| **Combined Total** | **25,000** | **50,000** | **`53` curated (`106` active `en`+`hinglish` loc)** | **~24,947** |

> Standalone Hindi (`hi`) rows (**`474` total DB rows**, including all `301` Pilot V2 `hi` rows) are **archived safely** (`is_archived=True`, `review_status="retired"`) — **0 deletions**, **0 active `hi` rows**, and **excluded** from retrieval, evaluation, export, and quota math.

## 2. Quarantine Pilot V2 Coverage — Live EN+Hinglish Re-Evaluation (`N = 301`)
- **Passed All Strict Gates (`human_review_pending`, `draft`):** **`3 / 301`** (`0` auto-approved).
- **Rejected (`review_status="rejected"`):** **`298 / 301`** (including `11` deterministic game-format failures: `five_second_rule`: 8, `hot_seat`: 2, `this_or_that`: 1).
- **By Allocation (mean overall score):** `adult_relationship_5k:adult` (`n=75`, mean `7.91`, `4 >= 9`), `core_20k:teen` (`n=73`, mean `7.94`, `3 >= 9`), `core_20k:normal` (`n=68`, mean `7.97`, `6 >= 9`), `core_20k:adult` (`n=85`, mean `8.09`, `2 >= 9`).
- **By Game (mean overall score):** `never_have_i_ever` (`n=23`, `7.46`), `friendship_test` (`n=9`, `7.48`), `two_truths_and_a_lie` (`n=12`, `7.64`, `3 >= 9`), `most_likely_to` (`n=31`, `7.77`, `1 >= 9`), `would_you_rather` (`n=21`, `7.83`, `1 >= 9`), `rapid_fire` (`n=33`, `7.91`), `five_second_rule` (`n=9`, `7.93`), `finish_the_sentence` (`n=27`, `8.07`, `3 >= 9`), `truth_or_dare` (`n=61`, `8.14`, `4 >= 9`), `hot_seat` (`n=30`, `8.15`, `2 >= 9`), `this_or_that` (`n=10`, `8.27`, `1 >= 9`), `wrong_answers_only` (`n=35`, `8.38`).
- **By Mood (mean overall score):** `wholesome` (`n=8`, `7.08`), `romantic` (`n=21`, `7.46`), `deep` (`n=15`, `7.48`), `icebreaker` (`n=7`, `7.59`), `nostalgic` (`n=11`, `7.65`, `2 >= 9`), `competitive` (`n=19`, `7.78`), `awkward` (`n=22`, `7.85`), `chaotic` (`n=33`, `7.97`), `mysterious` (`n=29`, `8.07`, `3 >= 9`), `spicy` (`n=13`, `8.14`), `funny` (`n=56`, `8.16`, `3 >= 9`), `reckless` (`n=17`, `8.30`, `2 >= 9`), `savage` (`n=50`, `8.37`, `5 >= 9`).
- **By Targeting:** `COUPLE_VS_COUPLE` (`22`, `7.77`), `TEAM` (`17`, `7.78`), `ALL_PLAYERS` (`97`, `7.86`), `MULTI_PAIR` (`2`, `7.94`), `SUBGROUP` (`25`, `8.05`), `PAIR` (`69`, `8.08`), `INDIVIDUAL` (`69`, `8.16`).
- **By Intensity:** `1` (`2`, `7.63`), `2` (`114`, `7.81`), `3` (`116`, `7.99`), `5` (`9`, `8.07`), `4` (`60`, `8.30`).
- **Sparse Areas Requiring Targeted Batches:** `MULTI_PAIR` (`2`), Intensity `1` (`2`), `icebreaker` (`7`), `wholesome` (`8`), `five_second_rule` (`9`, format-fixed), and `friendship_test` (`9`).
