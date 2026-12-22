# After Hours — Content Approval Workflow

## 1. Explicit Lifecycle States (`LifecycleState` on `QuestionTemplate`)
`generated` → `schema_validated` → `safety_validated` → `deduplicated` → `quality_eval_pending` → `revision_required` → `quality_validated` → `localization_validated` → `human_review_pending` → `approved` → `published` | `rejected` | `retired`.

## 2. Production Visibility & Accounting Rules
- Only `review_status = 'approved'` (and `is_synthetic = False`) templates are ever queried by `QuestionRetrievalEngine`.
- Schema validation or AI critic passes **never** auto-approve a template (`review_status` stays `draft` under `lifecycle_state = 'human_review_pending'`).
- Reviewer actions (`POST /api/v1/admin/templates/{id}/review/`) create immutable `ContentReview` audit logs and update `review_status` + `lifecycle_state` atomically across `QuestionTemplate` and its active `QuestionLocalization` rows (active English rows).
- Every template stores `ContentQualityEvaluation` history (`rubric_version`, `generator_model`, `evaluator_model`, `editor_model`, 15 `dimension_scores`, `adversarial_flags`, `localization_scores`, `revision_count`, `rejection_reasons`).
- Quota dashboards (`GET /api/v1/admin/coverage-matrix/`) and `GET /api/v1/admin/quality-overview/` distinguish generated drafts, rejected items, pending human review, and approved production inventory independently.

## Facilitate a real group playtest

1. Sign in with a reviewer account and use **Saved Groups** to build the actual table. Include only the people present. Set the group's maturity mode and confirm age, relationship and comfort settings before play.
2. In **Content Studio**, open **Draft Playtest Deck** and select the saved group. Use the game, mood, maturity and intensity filters if needed. Deal a new deck to refresh choices.
3. Read the rendered card and choices aloud. For a table-led round, the reviewer runs the timer and announces any scoring or tie rule. Confirm mutual willingness when the deck asks for consent. Use **Next or skip** without penalty.
4. After each card, ask for optional reactions and record only the yes/no items the table volunteers. The studio displays response counts per item. Do not enter personal or private game answers in review notes.
5. Finish the group session before making editorial decisions in the review queue. A playtest response does not change a card's review status.

The shared deck applies the group's maturity, size, comfort and relationship eligibility. Private handoff cards remain in editorial preview because a shared reviewer screen cannot guarantee private delivery. Ordinary gameplay continues to use approved English cards only.
