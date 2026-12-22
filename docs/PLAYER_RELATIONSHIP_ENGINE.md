# After Hours — Player & Relationship Engine

## 1. Player Profiles & Age Eligibility
- `age_band`: `child` (`<13`), `teen` (`13–17`), `adult` (`18+`), `unknown`.
- Session maturity mode is capped by the **most restrictive participant** (`child`/`unknown -> normal`; `teen -> teen`; all `adult` + `adult_verified -> adult`).
- If a minor or unverified player joins an active adult session (or a linked profile becomes minor), adult eligibility is immediately invalidated and the session safely downgrades.
- Comfort boundaries (`excluded_topics`, `max_intensity` `1–5`, `allow_physical_contact` opt-out) intersect restrictively across active participants without ever revealing whose boundary caused a filter.

## 2. Complex Pairwise Graph & Multi-Couple Resolution
Relationship types: `friends`, `best_friends`, `partners`, `spouses`, `siblings`, `parent_child`, `child_parent`, `relatives`, `colleagues`, `acquaintances`, `unspecified`.

- Never classify an entire group under one label; maintain pairwise edges (e.g. Aryan & Ananya = `partners`, Rohan & Priya = `partners`, Aryan & Rohan = `siblings`, Sneha & Karan = `friends` simultaneously).
- Sensitive labels (`partners`, `spouses`) require `confirmation_state == 'confirmed'` and zero prohibited familial overlap (`siblings`, `parent_child`, `child_parent`, `relatives`).
- Couples resolved via `extract_confirmed_couples()` feed `PAIR`, `MULTI_PAIR`, and `COUPLE_VS_COUPLE` targeting, ensuring couples are **never** crossed or swapped into non-partner pairings for romantic challenges.
