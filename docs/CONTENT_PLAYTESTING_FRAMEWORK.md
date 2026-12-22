# After Hours — Content Playtesting & Calibration Framework

## 1. Privacy-Preserving Telemetry (`PlaytestFeedback` + `POST /api/v1/playtesting/feedback/`)
Playtest feedback collects **structured entertainment signals only** — never intimate confessions, personal partner answers, or sensitive player disclosures:
1. `entertaining_score` (`1..10`) — Was the question genuinely entertaining?
2. `created_reaction` (`bool`) — Did it spark an interesting reaction or laugh?
3. `matched_mood` (`bool`) — Did it fit the selected mood?
4. `felt_repetitive` (`bool`) — Did it feel repetitive?
5. `natural_wording` (`bool`) — Was the phrasing natural in the selected language?
6. `relationship_comfortable` (`bool`) — Was it comfortable for the group's actual relationships?
7. `want_another_round` (`bool`) — Would players keep playing?
8. `would_recommend` (`bool`) — Would they recommend After Hours to friends?

## 2. UI Integration & Calibration Loop
- **Gameplay Stage (`GameplayStage.tsx`):** Discreet optional 1-tap `ThumbsUp` reaction pulse alongside `Flag` (`Report prompt`) without interrupting flow.
- **Reviewer Calibration (`GET /api/v1/admin/quality-overview/`):** Compares automated `ContentQualityEvaluation.overall_score` against real human `PlaytestFeedback.avg_entertaining_score`. Automated `9+/10` AI evaluations alone are never treated as proof of real-world entertainment until corroborated by human review and playtesting.
