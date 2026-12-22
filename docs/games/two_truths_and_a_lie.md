# Game Spec: Two Truths and a Lie (`two_truths_and_a_lie`)

- **Min/Max Players:** 2–20 | **Offline:** Yes | **Devices:** Pass-the-phone (handoff), Multi-device, TV Display
- **Quota:** 200 N / 100 T / 100 A = **400** (`prompt_kind = theme`)
- **Rules:** Library supplies a **theme** (e.g., "Childhood mishaps", "Travel adventures"), never fabricated personal facts. Active player privately inputs 3 statements and marks 1 as the lie behind a Privacy Handoff screen. Group guesses which statement is the lie, then active player reveals the answer.
- **State Transitions:** `SELECTING (submit_statements with lie_index) -> PRESENTED -> COLLECTING (submit_guess) -> REVEAL -> COMPLETED | SKIPPED`.
- **Screen States:** Theme card + Privacy Handoff -> 3-statement composer (1 marked Lie, masked after submit) -> Statement cards for group guessing -> Lie reveal & score update.
- **Eligibility:** Standard age/maturity & topic filters.
- **Scoring:** `+1` per guesser who spots the lie; `+1` to storyteller if majority fooled.
- **Tests:** `lie_index` strictly omitted from public snapshot before `REVEAL`, validation requiring 3 non-empty statements & valid index `0..2`, scoring math.
