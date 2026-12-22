# Game Spec: Wrong Answers Only (`wrong_answers_only`)

- **Min/Max Players:** 2–20 | **Offline:** Yes | **Devices:** Pass-the-phone, Multi-device, TV Display
- **Quota:** 200 N / 300 T / 300 A = **800** (`prompt_kind = wrong_answer`)
- **Rules:** Presents a question or scenario expecting hilariously wrong answers. Players share verbally or submit entries; optional group vote selects funniest answer.
- **State Transitions:** `PRESENTED -> COLLECTING (submit_answer | vote_winner) -> REVEAL -> COMPLETED | SKIPPED`.
- **Screen States:** Question card -> Optional text entry / verbal mode -> Funniest answer highlight -> Next round.
- **Eligibility:** Standard age/maturity & topic filters; submitted text is transient and HTML-escaped.
- **Scoring:** Optional `+1` to voted funniest player.
- **Tests:** Transient answer clearing on completion/history export, XSS escaping, skip support.
