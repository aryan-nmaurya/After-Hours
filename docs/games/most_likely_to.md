# Game Spec: Most Likely To (`most_likely_to`)

- **Min/Max Players:** 3–20 | **Offline:** Yes | **Devices:** Pass-the-phone (handoff), Multi-device, TV Display
- **Quota:** 400 N / 1,000 T / 1,000 A = **2,400** (`prompt_kind = nomination`)
- **Rules:** Prompt asks "Who is most likely to...?". Each participant nominates an eligible player (either verbal group consensus or private pass-the-phone sequential voting). Aggregate tally reveals winner(s) without exposing who voted for whom when private mode is active.
- **State Transitions:** `PRESENTED -> COLLECTING (submit_vote) -> REVEAL -> COMPLETED | SKIPPED`.
- **Screen States:** Prompt banner -> Handoff curtain (if private pass-the-phone) -> Player nomination grid -> Winner aggregate reveal.
- **Eligibility:** Minimum **3 players** strictly enforced; disabled with clear reason for 2 players.
- **Scoring:** Nominated winner(s) gain `+1` spotlight badge; no penalty for skips.
- **Tests:** Rejects `< 3` players, duplicate vote prevention, aggregate-only reveal privacy.
