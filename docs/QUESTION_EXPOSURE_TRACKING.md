# After Hours — Question Exposure Tracking

## 1. Authoritative Persistence
- Every presented template is recorded atomically in `QuestionExposure(session_id, player_id, template_id, cluster_id, exposed_at)` alongside `GameRound.template_id`.
- Database `UniqueConstraint(fields=["session", "template"], condition=Q(template__isnull=False), name="uniq_session_master_template")` guarantees zero same-session repetition under concurrent requests or retries.
- Same-session exclusions cover all games, players, couples, subgroups, locales, skipped rounds, paused/resumed transitions, and browser refreshes.

## 2. 4-Tier Historical Novelty Ranking
When starting a new session across saved profiles or groups, `QuestionRetrievalEngine` scores candidates using historical `QuestionExposure`:
1. **Tier 1 (Highest Priority):** Unseen by **all** active participants.
2. **Tier 2:** Unseen by the **targeted** active player/couple.
3. **Tier 3:** Seen by **fewer** active participants.
4. **Tier 4:** **Oldest** last exposure timestamp (`exposed_at`).

## 3. Privacy Guarantees
Exposure records store only `session_id`, `player_id`, `template_id`, `cluster_id`, and timestamp — never intimate answers, declined prompt reasons, or private physical-contact completion details. Deletion cascades remove all participant exposure history.
