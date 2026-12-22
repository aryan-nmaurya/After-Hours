# After Hours — Gameplay Unpredictability Design

## 1. Core Principles
After Hours blends mood rotation, non-linear intensity pacing, couple/player fairness, and surprise twists so sessions feel lively and spontaneous without breaking safety or setup simplicity:
- **Zero spoiler snapshots**: `GameSessionSnapshotSerializer` reveals only the active round's `selected_mood`, `mood_label`, `is_surprise_round`, and `surprise_event`. No upcoming mood sequence or queue is exposed to clients.
- **No manual complexity**: Players never configure cooldown integers, weight curves, or transition matrices.

## 2. Non-Linear Wave Intensity Curve
Instead of rising linearly (`1 → 2 → 3 → 4 → 5`), `MoodOrchestrationEngine.target_intensity_for_round` follows a wave offset pattern (`[0, 1, 2, -1, 1, 2, 0, 2, -1, 1]`) layered atop the mood's base intensity, with:
- Deliberate cool-down dips (`-2`) after two consecutive rounds of intensity `≥ 4`.
- Strict ceilings: `normal ≤ 2`, `teen ≤ 3`, `adult ≤ 5`, and further bounded by individual `comfort_boundaries.max_intensity`.

## 3. Contrast Transitions & Surprise Twists
- **Contrast boost (`1.45×`)**: High-vulnerability moods (`deep`, `awkward`, `spicy`) boost playful recovery moods (`funny`, `chaotic`, `wholesome`), while warm openers boost `reckless`, `savage`, or `romantic`.
- **Controlled surprise rounds**: In `mix` and `surprise` modes after round 1, eligible rounds may trigger a Surprise Twist (`rapid_spotlight`, `unexpected_twist`, `group_wild_card`, or `couple_spark` when confirmed adult couples are present), accompanied on supported mobile browsers by subtle haptics (`navigator.vibrate(40)`) and an animated `Surprise Twist` badge.
- **Safety invariant**: Surprise mechanics never unlock unselected games, unverified minors, prohibited relationship targets, or declined contact types.
