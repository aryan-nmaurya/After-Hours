# After Hours — Question Quality & Safety Guidelines

> Historical evidence from the prior multilingual workflow. The current English-only scope and release status are in [Implementation Status](../IMPLEMENTATION_STATUS.md). Use the [specialist briefs](BULK_AUTHORING_ORCHESTRATION.md) and [editorial rubric](QUESTION_QUALITY_SCORING_RUBRIC.md) for new work.

## 1. Cross-Cutting Metadata Model
Every `QuestionTemplate` carries:
- `primary_mood`: Canonical mood from the 13-mood catalogue (`MOOD_TAGS`).
- `mood_tags` + `mood_weights`: Multi-mood classifications and relevance scores.
- `surprise_eligible`: Boolean flag indicating suitability for Surprise Twist rounds.
- `entertainment_style`: Tone marker (`social_spark`, `playful_roast`, `couple_chemistry`, `wildcard`, etc.).

All mood tags sit **cross-cuttingly** across the 25,000-template / 50,000-localization target (`4K` Normal, `8K` Teen, `8K` Original Adult, `5K` Adult Relationship Expansion; `en` + `hinglish`) without inflating or duplicating quota counts.

## 2. Tone & Entertainment Bar
- **Natural phrasing**: Prompts read like lively real-world party questions, avoiding stiff translations or robotic boilerplate.
- **Natural Hinglish**: Uses natural urban bilingual phrasing rather than word-for-word literal substitution.
- **Playful Reckless vs. Unsafe**: `reckless` covers socially bold theatrics (e.g., dramatic confessions to furniture, absurd dares); physical danger (roofs, balconies, traffic, fire, intoxication) is rejected by `screen_template_content`.
- **Playful Savage vs. Cruel**: `savage` pokes gentle fun at habits or dating lore; hateful, degrading, or humiliating terms (`worthless`, `despise`, `ugly`, `loser`, etc.) are rejected automatically.
- **Adult Spicy Gating**: `spicy` templates require `maturity_bucket="adult"` and respect relationship labels & explicit mutual willingness.
