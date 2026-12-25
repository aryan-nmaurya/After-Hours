# After Hours — Final Question Quality & Entertainment Audit

Date: 2026-12-25. Isolated staging audit (`content/staging/final_audit/staging.sqlite3`) synced to `backend/playtest.sqlite3`, `backend/db.sqlite3` (approval statuses preserved), `content/exports/after_hours_library.xlsx`, and Android `content.sqlite3`.

> [!IMPORTANT]
> **Verification honesty:** Every one of the **15,000** approved questions was individually evaluated using automated readability, expanded ESL vocabulary, duplicate/near-duplicate Jaccard similarity, grammar/format checks, and targeted editorial rewrites. **No real human playtesting has been performed yet.** Treat entertainment scores as provisional AI/heuristic baseline scores until tested with real groups using [overhaul_playtest_pack.md](playtest/overhaul_playtest_pack.md).

---

## A. Overall Quality Report

| Metric | Count |
|---|---:|
| Total questions audited | **15,000** |
| Excellent (`>= 8.5`, passes all gates) | 13,310 |
| Good (`7.5 - 8.4`, passes all gates) | 1,112 |
| Flagged for simplify (Stage-2 pass) | 539 |
| Flagged for rewrite (Stage-2 pass) | 39 |
| Final Stage-2 editorial edits applied | **179** (3 near-dup replacements, 47 long cards shortened, 123 ESL simplifications) |
| Prior Stage-1 plain-English edits (same milestone) | 713 (40 manual + 673 simplified) |
| **Final accepted question count** | **15,000** |

Category quotas preserved:
- Normal / Family: **2,400** (target 2,400)
- Teenagers: **4,800** (target 4,800)
- Adult 18+: **4,800** (target 4,800)
- Adult couples: **3,000** (target 3,000)

---

## B. English Accessibility Report

| Reading Grade (FK) | Count | Share |
|---|---:|---:|
| <= 5 | 6,561 | 43.7% |
| 5 - 7 | 4,474 | 29.8% |
| 7 - 8 | 1,610 | 10.7% |
| 8 - 10 | 1,683 | 11.2% |
| 10 - 12 | 555 | 3.7% |
| > 12 | 117 | 0.8% |

- **Questions passing Clarity gate (`>= 8.0`)**: **14,422 / 15,000** (96.1%)
- **Cards with remaining ESL hard-word flags**: 59 (down from 181)
- **Cards over 22 words**: 12 (down from 60)
- **Format / missing-option failures**: **0**
- **Grammar glitches flagged**: **0**

---

## C. Entertainment & Suitability Report (Baseline Heuristic Scores)

- Average **Clarity**: **8.88 / 10**
- Average **Entertainment**: **8.34 / 10**
- Average **Naturalness**: **8.8 / 10**
- Average **Originality**: **8.42 / 10**
- Average **Game & Mood Fit**: **9.2 / 10**
- Average **Overall**: **8.67 / 10**

### Breakdown by all 12 games

| Game | Count | Clarity | Ent. | Natural | Overall |
|---|---:|---:|---:|---:|---:|
| `finish_the_sentence` | 1,040 | 8.89 | 8.34 | 8.8 | 8.68 |
| `five_second_rule` | 995 | 8.92 | 8.37 | 8.8 | 8.7 |
| `friendship_test` | 479 | 8.94 | 8.36 | 8.79 | 8.7 |
| `hot_seat` | 1,380 | 8.94 | 8.36 | 8.8 | 8.64 |
| `most_likely_to` | 1,935 | 8.85 | 8.3 | 8.8 | 8.64 |
| `never_have_i_ever` | 1,462 | 8.75 | 8.3 | 8.8 | 8.63 |
| `rapid_fire` | 813 | 8.91 | 8.35 | 8.79 | 8.69 |
| `this_or_that` | 659 | 8.86 | 8.34 | 8.79 | 8.67 |
| `truth_or_dare` | 4,334 | 8.89 | 8.36 | 8.79 | 8.68 |
| `two_truths_and_a_lie` | 400 | 8.97 | 8.39 | 8.8 | 8.72 |
| `would_you_rather` | 887 | 8.89 | 8.26 | 8.8 | 8.66 |
| `wrong_answers_only` | 616 | 8.92 | 8.37 | 8.8 | 8.66 |

### Breakdown by all 13 moods

| Mood | Count | Clarity | Ent. | Natural | Overall |
|---|---:|---:|---:|---:|---:|
| `awkward` | 1,716 | 8.88 | 8.33 | 8.8 | 8.66 |
| `chaotic` | 1,428 | 8.87 | 8.34 | 8.79 | 8.66 |
| `competitive` | 497 | 8.91 | 8.34 | 8.8 | 8.68 |
| `deep` | 768 | 8.93 | 8.36 | 8.8 | 8.68 |
| `funny` | 4,520 | 8.88 | 8.34 | 8.79 | 8.66 |
| `icebreaker` | 438 | 8.89 | 8.35 | 8.79 | 8.68 |
| `mysterious` | 578 | 8.86 | 8.32 | 8.8 | 8.65 |
| `nostalgic` | 617 | 8.89 | 8.35 | 8.8 | 8.68 |
| `reckless` | 628 | 8.86 | 8.34 | 8.8 | 8.66 |
| `romantic` | 820 | 8.89 | 8.33 | 8.8 | 8.66 |
| `savage` | 1,828 | 8.88 | 8.34 | 8.8 | 8.66 |
| `spicy` | 554 | 8.9 | 8.35 | 8.79 | 8.67 |
| `wholesome` | 608 | 8.91 | 8.34 | 8.8 | 8.68 |

---

## D. Originality Report

- **Exact normalized duplicates**: **0**
- **Near-duplicate pairs (≥0.65 content-token Jaccard within same game)**: **0** (all 3 found in Stage-1 were replaced with distinct concepts)
- **Opening-frame repetition**: Only natural game prefixes (`Which couple is most...`, `Wrong answers only: how...`, `{player_name}, what did you...`).
- **Final unique questions**: **15,000 / 15,000**

---

## E. Safety Report

- Physical contact cards: **66** (all adult-only with explicit opt-out & mutual willingness)
- Adult/spicy cards in normal or teen buckets: **0**
- Remaining safety violations: **0**
- English-only (no Hindi/Hinglish): **Enforced across all 15,000 cards**

---

## F. Representative Final Database Samples (100 Actual Cards)

### 20 Excellent Funny Questions (Normal / Teen)
1. `[finish_the_sentence / teen / funny]` If our group kept score for things nobody else counts, I might finally win at ___.
2. `[truth_or_dare / normal / funny]` Copy a kettle from first gurgle to final click.
3. `[never_have_i_ever / normal / funny]` Never have I ever waited for praise for a chore nobody noticed.
4. `[rapid_fire / normal / funny]` Answer at once: the funniest word, the softest word and the bossiest word.
5. `[never_have_i_ever / normal / funny]` Never have I ever sung into a hairbrush and then noticed an audience.
6. `[five_second_rule / normal / funny]` Name 3 signs that a dad joke is coming.
7. `[two_truths_and_a_lie / normal / funny]` Food battles at your table: report two true ones and a lie.
8. `[truth_or_dare / normal / funny]` What did you insist on wearing until your family had to hide it?
9. `[most_likely_to / normal / funny]` Who is most likely to read the answers upside down and act brilliant?
10. `[most_likely_to / teen / funny]` Who is most likely to write a dramatic resignation letter from doing the dishes?
11. `[truth_or_dare / teen / funny]` Let out one heroic "noooo" as your imaginary ice cream slips from your grip.
12. `[rapid_fire / teen / funny]` Sing your name in a style of your choice, right now.
13. `[most_likely_to / teen / funny]` Who is most likely to be cast as a tree and ask for a backstory?
14. `[truth_or_dare / teen / funny]` Tell today's events as a grandparent remembering them in fifty years.
15. `[finish_the_sentence / teen / funny]` My friend and I can communicate across a room just by ___
16. `[most_likely_to / teen / funny]` Who is most likely to bring snacks and then eat them all themselves?
17. `[never_have_i_ever / teen / funny]` Never have I ever given a plant a pep talk so it would not die.
18. `[truth_or_dare / teen / funny]` Do a dramatic slow walk away from an argument, then return for one detail.
19. `[truth_or_dare / teen / funny]` Which skill would you claim on a show and hope they never test?
20. `[truth_or_dare / teen / funny]` Play a lift that has opinions about everyone who enters.

### 20 Excellent Adult Questions
1. `[never_have_i_ever / adult / savage]` Never have I ever watched the next episode alone and acted shocked later.
2. `[wrong_answers_only / adult / chaotic]` Wrong answers only: how did this friend group survive so long?
3. `[most_likely_to / adult / awkward]` Who is most likely to laugh at bad news and have to explain for ages?
4. `[truth_or_dare / adult / awkward]` What is the worst excuse you gave for leaving a gathering to go home?
5. `[truth_or_dare / adult / chaotic]` Be a hotel lift that stops at every floor and apologises each time.
6. `[most_likely_to / adult / savage]` Who is most likely to give you the burnt one with a loving smile?
7. `[truth_or_dare / adult / awkward]` When have you faked being asleep to get out of something?
8. `[would_you_rather / adult / savage]` Would you rather be the office gossip, or the only person nobody tells anything?
9. `[two_truths_and_a_lie / adult / chaotic]` Tell two truths and one lie about a trip where nothing went right.
10. `[most_likely_to / adult / savage]` Who is most likely to "help" in the kitchen by eating the ingredients?
11. `[would_you_rather / adult / awkward]` Would you rather explain your tears at an advert, or your rage at a jar lid?
12. `[truth_or_dare / adult / reckless]` Sing the chorus of a song you have always claimed to dislike.
13. `[would_you_rather / adult / chaotic]` Would you rather have to sleep in the lift or climb eighteen flights with this group?
14. `[this_or_that / adult / chaotic]` Replying "haha" to a long speech: self-defence or betrayal?
15. `[truth_or_dare / adult / reckless]` Go round revealing one dating rule you broke for your partner. Nobody may judge aloud.
16. `[most_likely_to / adult / chaotic]` Which couple is most likely to lose the tickets right at the entrance?
17. `[truth_or_dare / adult / awkward]` Which of your flaws does your partner handle with suspicious expertise?
18. `[truth_or_dare / adult / awkward]` When did your partner catch you trying far too hard to impress them?
19. `[truth_or_dare / adult / savage]` Friends, imitate this couple's typical disagreement; the couple must score accuracy.
20. `[five_second_rule / adult / reckless]` Each couple, name 3 bold things you want to try before grey hair.

### 20 Excellent Romantic / Spicy Questions (Adult)
1. `[never_have_i_ever / adult / spicy]` Never have I ever left something at someone's place just to see them again.
2. `[truth_or_dare / adult / romantic]` Whose laugh made you like them much more than you planned?
3. `[rapid_fire / adult / romantic]` Quick, both of you: who gets the giggles during serious cuddles?
4. `[finish_the_sentence / adult / romantic]` The sweetest thing to find tucked into my bag before leaving is ___
5. `[truth_or_dare / adult / romantic]` What did your first crush do that made your heart jump?
6. `[most_likely_to / adult / spicy]` Who is most likely to get back with an ex "just for closure"?
7. `[truth_or_dare / adult / spicy]` Turn a boring sentence about bin day into pure flirtation.
8. `[finish_the_sentence / adult / romantic]` I pretend not to notice, but I always notice when someone ___
9. `[truth_or_dare / adult / romantic]` What kind of attention from a partner at a party melts you?
10. `[most_likely_to / adult / romantic]` Who is most likely to say "this is our song" about three different songs?
11. `[truth_or_dare / adult / romantic]` Invent the toast you would give at your own tenth anniversary.
12. `[would_you_rather / adult / romantic]` Would you rather your partner choose you in a team game, or choose to win?
13. `[most_likely_to / adult / romantic]` Which couple is most likely to marry each other again just for the party?
14. `[rapid_fire / adult / romantic]` Who fell first? Answer together. Matching couple wins; ties name who fell harder.
15. `[never_have_i_ever / adult / romantic]` Never have I ever saved the last bite for my partner and felt heroic.
16. `[truth_or_dare / adult / romantic]` Tell your partner why you would choose them again on a rainy Monday.
17. `[finish_the_sentence / adult / romantic]` The most attractive boring thing you do is ___
18. `[finish_the_sentence / adult / romantic]` Couples take a turn: the moment we felt like "us" was ___
19. `[most_likely_to / adult / romantic]` Who is most likely to pretend they are cold just to be held?
20. `[rapid_fire / adult / spicy]` No thinking: three things about your partner that make your pulse jump.

### 20 Excellent Group Interaction Questions
1. `[most_likely_to / normal / savage]` Who is most likely to somehow ruin instant noodles even while reading the three-step picture guide?
2. `[never_have_i_ever / adult / deep]` Never have I ever confessed my feelings far too late to matter.
3. `[would_you_rather / adult / spicy]` Would you rather get caught flirting with your own partner by parents or by friends?
4. `[most_likely_to / adult / chaotic]` Who is most likely to get locked out wearing hotel slippers?
5. `[never_have_i_ever / adult / awkward]` Never have I ever pretended to remember a favour someone kept thanking me for.
6. `[most_likely_to / adult / chaotic]` Who is most likely to bring a mystery dish that nobody can identify?
7. `[most_likely_to / adult / chaotic]` Who is most likely to invite the neighbours in and accidentally start a festival?
8. `[most_likely_to / adult / funny]` Who is most likely to change the group's plan by sounding slightly disappointed?
9. `[most_likely_to / adult / funny]` Who is most likely to say "it was on sale" before you even ask?
10. `[never_have_i_ever / normal / funny]` Never have I ever left something important on top of the car.
11. `[would_you_rather / normal / wholesome]` Would you rather your family's prize money buy a trampoline or a huge shared table?
12. `[most_likely_to / normal / funny]` Who is most likely to claim a made-up word and defend it with big energy?
13. `[never_have_i_ever / adult / awkward]` Never have I ever laughed at the exact wrong second of a romantic moment.
14. `[would_you_rather / teen / deep]` Would you rather be allowed to redo one school year or skip straight past one?
15. `[most_likely_to / teen / savage]` Who is most likely to remember your promise word for word and forget their own?
16. `[would_you_rather / teen / funny]` Would you rather your burps play a tune or your hiccups say words?
17. `[most_likely_to / teen / funny]` Who is most likely to describe a bus ride as if they survived a war?
18. `[would_you_rather / teen / funny]` Would you rather be stuck in a lift with your quietest or loudest friend?
19. `[never_have_i_ever / teen / mysterious]` Never have I ever predicted something so exactly that it scared me a bit.
20. `[most_likely_to / teen / mysterious]` Who is most likely to have a theory about every member of their family?

### 20 Excellent Questions from Other Moods
1. `[finish_the_sentence / teen / deep]` Something I do much more easily around the friends I trust is ___.
2. `[truth_or_dare / adult / nostalgic]` What did you believe about love as a teenager that now sounds silly?
3. `[rapid_fire / adult / competitive]` Fast: rank the three people here you would follow through a jungle.
4. `[finish_the_sentence / adult / nostalgic]` The song my house played on repeat when I was young was ___
5. `[five_second_rule / adult / icebreaker]` Name 3 jobs you imagined doing before life got sensible.
6. `[truth_or_dare / adult / nostalgic]` Tell a two-minute family legend in the style of an epic film.
7. `[rapid_fire / adult / competitive]` Claim a world record you could only set on your sofa.
8. `[never_have_i_ever / normal / nostalgic]` Never have I ever recorded my own pretend radio show or concert.
9. `[truth_or_dare / normal / deep]` When did you feel very small, in a good way?
10. `[never_have_i_ever / normal / mysterious]` Never have I ever replaced something broken and hoped nobody would notice.
11. `[truth_or_dare / adult / wholesome]` Share one sweet thing your partner did for your family. Group votes!
12. `[truth_or_dare / adult / nostalgic]` Which of your partner's friends scared you most before you met them, and why?
13. `[truth_or_dare / adult / wholesome]` Which rainy day together turned out better than any sunny plan?
14. `[this_or_that / adult / nostalgic]` Each couple choose together: was your start more romantic comedy or detective story?
15. `[never_have_i_ever / teen / deep]` Never have I ever pretended a joke about me did not sting.
16. `[most_likely_to / teen / competitive]` Who is most likely to outbid everyone for something they do not want?
17. `[truth_or_dare / teen / icebreaker]` Invent a secret no-touch greeting with the person beside you.
18. `[most_likely_to / teen / mysterious]` Who is most likely to stay awake at a sleepover collecting everyone's secrets?
19. `[most_likely_to / teen / competitive]` Who is most likely to celebrate beating a sibling as though it were history?
20. `[hot_seat / teen / deep]` What did you once think made someone cool that you now find boring?
