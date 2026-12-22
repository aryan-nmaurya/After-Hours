# Game Spec: Rapid Fire (`rapid_fire`)

- **Min/Max Players:** 2–20 | **Offline:** Yes | **Devices:** Pass-the-phone, Multi-device, TV Display
- **Quota:** 300 N / 500 T / 400 A = **1,200** (`prompt_kind = rapid`)
- **Rules:** Active player faces a timed burst of quick prompts (default 30s, configurable 15–60s). Player taps `Answered` or `Pass` rapidly until timer expires or burst finishes.
- **State Transitions:** `PRESENTED (start_timer -> answer_item | pass_item | finish_burst) -> REVEAL -> COMPLETED | SKIPPED`.
- **Screen States:** Ready screen (`Start 30s Burst` for `[Player]`) -> Active countdown + streak counter -> Burst summary.
- **Eligibility:** Single active player spotlight; respects turn fairness & topic boundaries.
- **Scoring:** `+1` per answered item during burst; zero penalty for passes.
- **Tests:** Timer deadline tracking, multiple rapid actions per round, zero-penalty pass, safe switch only after burst finishes.
