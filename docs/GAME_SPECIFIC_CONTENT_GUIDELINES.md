# After Hours — Game-Specific Content Guidelines

Aligned with `GAME_MECHANIC_BRIEFS` & `MOOD_GAME_COMPATIBILITY` (`backend/apps/intelligence/taxonomy.py`):

| Game | Core Mechanic Rule | Excluded/Restricted Moods |
|---|---|---|
| `truth_or_dare` | Split cleanly into `truth` (revealing confession) vs `dare` (live playable room action) | `competitive` kept for timed mini-games |
| `never_have_i_ever` | First-person confession statement uncovering past experiences (`Never have I ever...`) | Avoid pure action dares |
| `most_likely_to` | Group voting prompt (`Who is most likely to...`) centered on personality quirks | Avoid generic tie-less facts |
| `would_you_rather` | Vivid 2-option dilemma with concise `options.en` | Must create split debate |
| `this_or_that` | Snappy binary preference (`A vs B`) with crisp options | Avoid long multi-clause essays |
| `rapid_fire` | High-tempo verbal volley or 3-item sprint | Requires instant comprehension |
| `five_second_rule` | Name 3 oddly specific items under a 5-second clock | Must have >3 funny answers |
| `hot_seat` | Rapid group spotlight questioning one player | Keep playful, non-hostile |
| `wrong_answers_only` | Must start cleanly with `"Wrong answers only:"` and reward creative nonsense | Avoid serious `deep` prompts |
| `finish_the_sentence` | Setup ending with `...` crafted for comedic/revealing completions | Avoid `spicy`/`competitive` mismatch |
| `two_truths_and_a_lie` | Specific creative theme (`Theme: ...`) guiding players' 2 truths + 1 bluff | Avoid bland bio trivia |
| `friendship_test` | Memory/preference challenge with 4 localized options (`normal`/`teen` only, 0 adult quota) | `spicy`, `romantic`, `deep` excluded |
