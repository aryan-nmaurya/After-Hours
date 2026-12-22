# Game Spec: Hot Seat (`hot_seat`)

- **Min/Max Players:** 2–20 | **Offline:** Yes | **Devices:** Pass-the-phone, Multi-device, TV Display
- **Quota:** 100 N / 400 T / 500 A = **1,000** (`prompt_kind = hot_seat`)
- **Rules:** One player takes the Hot Seat for a short sequence (default 3 prompts per seat). Group asks/reads the prompts; active player can skip any prompt freely. Limits consecutive Hot Seat turns via fairness cap.
- **State Transitions:** `PRESENTED (next_prompt | skip_prompt | finish_seat) -> COMPLETED | SKIPPED`.
- **Screen States:** Hot Seat spotlight banner (`Prompt 1 of 3` for `[Player]`) -> Prompt card -> `Answered` / `Skip` / `End Seat`.
- **Eligibility:** Prevents same player getting consecutive Hot Seat rounds when alternatives exist; respects comfort/relationship bounds.
- **Scoring:** `+1` per answered prompt in seat.
- **Tests:** Multi-prompt seat counter, consecutive-turn prevention, safe switch boundary only after seat completion.
