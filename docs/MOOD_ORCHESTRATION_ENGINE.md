# After Hours — Mood Orchestration Engine

## 1. Overview
The `MoodOrchestrationEngine` (`backend/apps/content/mood_engine.py`) dynamically selects moods and non-linear intensity targets per round while remaining 100% deterministic when seeded (`GameSession.random_seed`) and executing with **no external model calls**.

## 2. Supported 13-Mood Catalogue
Defined in `backend/apps/content/quotas.py` (`MOOD_TAGS` / `MOOD_DEFINITIONS`) and mirrored in `frontend/features/games/pilotPack.ts` (`MOOD_CATALOGUE`):

| Mood | Classification | Restraints / Safety Notes |
|---|---|---|
| `funny` | Comedy & playful embarrassment | Safe across Normal / Teen / Adult |
| `reckless` | Socially bold, unexpected dares | Must never involve physical danger, intoxication, or coercion |
| `savage` | Witty roasts & awkward truths | Must remain playful banter; abusive/degrading language rejected |
| `romantic` | Chemistry & affection | Respects confirmed relationship labels; couples boosted |
| `spicy` | Intimate & daring (18+ only) | Strictly blocked in Normal/Teen modes |
| `awkward` | Funny confessions & cringe stories | Safe social awkwardness |
| `deep` | Meaningful conversations | Cooldown `2` rounds to avoid emotional fatigue |
| `chaotic` | Absurd situations & wild cards | Great contrast shift after `deep` or `awkward` |
| `competitive` | Rivalries & timed showdowns | Pairs naturally with voting/speed games |
| `wholesome` | Positive appreciation | Used as recovery beats between intense rounds |
| `nostalgic` | Shared memories & throwbacks | Safe across Normal / Teen / Adult |
| `icebreaker` | Comfortable introductory prompts | Default anchor for early rounds or new groups |
| `mysterious` | Secrets, suspense & twists | High surprise-round affinity |

Legacy labels (`"emotional"` → `"deep"`, `"mature"` → `"spicy"`) normalize cleanly via `LEGACY_MOOD_ALIASES`.

## 3. Independent Mood Modes
Every session chooses one `mood_mode` independently of `selected_games` and `rotation_mode`:
1. **`single`**: Locks gameplay to a single selected mood.
2. **`mix`**: User chooses 2+ moods; engine rotates unpredictably using weighted selection, recent-mood cooldowns (`COOLDOWNS`), contrast transitions (`_CONTRAST_MAP`), and repeat penalties.
3. **`surprise`**: Dynamically blends all eligible moods for the active group without leaking upcoming moods in `GameSessionSnapshotSerializer`.

## 4. Integration Points
- **Retrieval Scoring (`backend/apps/content/retrieval.py`)**: Computes `eligible_mood_counts` over remaining filtered templates, calls `plan_next_round(...)`, boosts matches for `primary_mood`, `mood_tags`, and `mood_weights`, and updates `recent_moods`, `recent_intensities`, and `mood_exposure_counts` on exposure.
- **Mid-Session Adjustments (`POST /api/v1/sessions/{id}/moods/`)**: Updates `mood_mode` and `selected_moods`, invalidates cached Redis pools (`invalidate_session_pools`), and **never deletes `QuestionExposure`**.
