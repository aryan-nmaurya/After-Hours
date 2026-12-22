# Game Spec: Would You Rather (`would_you_rather`)

- **Min/Max Players:** 2–20 | **Offline:** Yes | **Devices:** Pass-the-phone, Multi-device, TV Display
- **Quota:** 400 N / 800 T / 800 A = **2,000** (`prompt_kind = dilemma`)
- **Rules:** Presents two distinct options (`option_a`, `option_b`). Players optionally vote A or B (group verbal or collected votes) and discuss; reveals percentage split.
- **State Transitions:** `PRESENTED -> COLLECTING (cast_choice) -> REVEAL -> COMPLETED | SKIPPED`.
- **Screen States:** Split VS cards (`Option A` vs `Option B`) -> Optional vote tally bar -> Next / Skip.
- **Eligibility:** Age/maturity ceiling; group-safe topic boundaries.
- **Scoring:** None required (tracks A/B split only).
- **Tests:** Requires valid two-option schema, vote tally percentages, skip transition.
