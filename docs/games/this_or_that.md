# Game Spec: This or That (`this_or_that`)

- **Min/Max Players:** 2–20 | **Offline:** Yes | **Devices:** Pass-the-phone, Multi-device, TV Display
- **Quota:** 300 N / 400 T / 300 A = **1,000** (`prompt_kind = binary`)
- **Rules:** Fast binary preference prompt (`option_a` / `option_b`) for active player or whole group. Designed for brisk pacing with zero required scoring.
- **State Transitions:** `PRESENTED (pick_option | complete | skip) -> COMPLETED | SKIPPED`.
- **Screen States:** Dual crisp choice pills -> Quick reaction flash -> Advance.
- **Eligibility:** Standard age/maturity & topic filters.
- **Scoring:** None.
- **Tests:** Fast single-tap resolution, binary option schema check, skip handling.
