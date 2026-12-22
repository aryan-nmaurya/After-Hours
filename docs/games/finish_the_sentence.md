# Game Spec: Finish the Sentence (`finish_the_sentence`)

- **Min/Max Players:** 2–20 | **Offline:** Yes | **Devices:** Pass-the-phone, Multi-device, TV Display
- **Quota:** 200 N / 200 T / 200 A = **600** (`prompt_kind = sentence`)
- **Rules:** Incomplete sentence prompt displayed for active player (or round-robin group). Player completes it aloud or in-app; sharing is optional and skip is always available.
- **State Transitions:** `PRESENTED (complete | skip) -> COMPLETED | SKIPPED`.
- **Screen States:** Sentence starter card with highlighted blank -> Optional text input -> `Done` / `Skip`.
- **Eligibility:** Relationship-aware for pair sentences; age & comfort filtered.
- **Scoring:** None required (optional `+1` participation).
- **Tests:** Placeholder rendering, optional input, non-retention of private text, skip.
