# Game Spec: Friendship Test (`friendship_test`)

- **Min/Max Players:** 2–20 | **Offline:** Yes | **Devices:** Pass-the-phone (handoff), Multi-device, TV Display
- **Quota:** 300 N / 300 T / 0 A = **600** (`prompt_kind = preference`)
- **Rules:** One subject player (`active_player`) answers a preference question privately (either selecting from template choices or entering a short answer) behind a Privacy Handoff screen. Other players guess what the subject picked, then the true answer is revealed. Compatible with friends, siblings, colleagues, families, and couples alike.
- **State Transitions:** `SELECTING (submit_secret_answer) -> COLLECTING (submit_guesses) -> REVEAL -> COMPLETED | SKIPPED`.
- **Screen States:** Privacy Handoff ("Only [Subject] look!") -> Secret choice selection -> Group guessing grid -> Reveal & match score.
- **Eligibility:** Normal & Teen approved content (`300 N / 300 T / 0 A`); adult sessions play using compatible Normal/Teen prompts (`maximum_age_if_applicable IS NULL`).
- **Scoring:** `+1` to each player who matches the subject's answer.
- **Tests:** Secret answer redacted until `REVEAL`, adult session eligibility using compatible Normal/Teen pool, subject excluded from guessing own answer.
