# Game Spec: Never Have I Ever (`never_have_i_ever`)

- **Min/Max Players:** 2–20 | **Offline:** Yes | **Devices:** Pass-the-phone, Multi-device, TV Display
- **Quota:** 400 N / 1,200 T / 1,400 A = **3,000** (`prompt_kind = statement`)
- **Rules:** Group prompt presented ("Never have I ever..."). In verbal pass-the-phone mode, group discusses and advances; in private/multi-device mode, players optionally select `have`, `never`, or `pass`.
- **State Transitions:** `PRESENTED -> COLLECTING (optional votes) -> REVEAL -> COMPLETED | SKIPPED`.
- **Screen States:** Statement card -> Optional Have/Never/Pass tracker -> Aggregate reveal -> Next round.
- **Eligibility:** Group-wide prompt; universal or group-compatible relationships; never increments individual `turn_count`.
- **Scoring:** Non-competitive tally (`have_count`, `never_count`); no forced disclosure.
- **Tests:** Group turn fairness invariance, aggregate counts, private response non-retention in history.
