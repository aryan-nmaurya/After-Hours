# Game Spec: 5 Second Rule (`five_second_rule`)

- **Min/Max Players:** 2–20 | **Offline:** Yes | **Devices:** Pass-the-phone, Multi-device, TV Display
- **Quota:** 300 N / 400 T / 300 A = **1,000** (`prompt_kind = five_second`)
- **Rules:** Active player is given a category ("Name 3..."). Timer runs for 5 seconds (configurable 5–10s). Self or group confirms `Succeeded` or `Time's Up` — no AI judge required.
- **State Transitions:** `PRESENTED (start_timer) -> COLLECTING (judge: success|failed|skip) -> REVEAL -> COMPLETED | SKIPPED`.
- **Screen States:** Category card -> 5s countdown ring -> Group confirmation buttons (`Got 3!` / `Missed` / `Skip`).
- **Eligibility:** Standard age/maturity & topic filters.
- **Scoring:** `+1` on confirmed success; `0` otherwise.
- **Tests:** Countdown timer action, manual confirmation, skip without penalty.
