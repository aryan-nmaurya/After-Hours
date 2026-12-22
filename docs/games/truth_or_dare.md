# Game Spec: Truth or Dare (`truth_or_dare`)

- **Min/Max Players:** 2–20 | **Offline:** Yes | **Devices:** Pass-the-phone, Multi-device, TV Display
- **Quota:** Truth (500 N / 1,200 T / 1,300 A = 3,000) + Dare (400 N / 1,200 T / 1,400 A = 3,000) = **6,000**
- **Rules:** Active player chooses `truth` or `dare`. System reveals an eligible prompt matching active player & optional target relationship. Player completes or skips without penalty or compulsory proof.
- **State Transitions:** `SELECTING (choose_kind: truth|dare) -> PRESENTED (complete | skip) -> COMPLETED | SKIPPED`.
- **Screen States:** Choice stage (`Truth` / `Dare` cards) -> Prompt Reveal card -> Optional target pill -> Action bar (`Done`, `Skip`, `Report`).
- **Eligibility:** Age/maturity ceiling, relationship compatibility for pair prompts, comfort boundaries.
- **Scoring:** Optional non-punitive completion count (`+1` completed, `0` skipped).
- **Tests:** Truth vs dare kind selection, age/relationship filtering, zero-penalty skip, turn fairness.
