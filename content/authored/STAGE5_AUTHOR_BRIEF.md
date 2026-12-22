# Stage 5 author brief

**Mandatory:** the plain English gate in `docs/QUESTION_QUALITY_SCORING_RUBRIC.md`.

Read this, then `docs/BULK_AUTHORING_ORCHESTRATION.md` (roles and moods). You write ONE shard:
`content/authored/batches/stage5_25000/{wave}_{role}.jsonl`, 200 English cards for the party game After Hours.
No external LLM APIs. Do not import into the database. Do not edit other shards or any code.

## How to write
- Hand-write every card. Never assemble cards with scripts, word lists, templates or combinations.
- Write in chunks of about 50 rows and save each chunk to the file at once, so an interruption loses little.
  If your shard file already has rows, keep them and continue after the last number.
- The library already holds 15,000+ cards. A new card must be a new idea: a different situation, action
  and payoff, not the old one with new nouns. Do not open earlier shards to copy their pattern, and do not
  keep a fixed running order of games or premises.
- Good: a concrete detail, an unexpected payoff, a clear action, room for a comeback. Short spoken English.
- Weak, do not write: generic "tell us about a time", stacked adjectives ("decadent magnetic radiant"),
  the same opening or closing clause over and over, filler words (quietly, harmless, tiny, secretly,
  dramatic, completely, instantly) more than rarely.
- Worn-out motifs, avoid: single socks, autocorrect, browser tabs, karaoke, group chats, snooze alarms,
  backpack bottoms, hotel rooms, blanket forts, escape rooms, trivia night, plant buying, "home safe" exits,
  plastic bag of bags, movie-trailer scrolling, rom-com poster poses, secret signal to leave a party.
- Your wave's setting pool is in your task message. Use each pool setting about 10 times (never more than 12);
  spread the remaining cards over other settings of your own.

## Row format (one JSON object per line)
```
{"canonical_key":"ag5_w06_com_001","content_pack":"core_20k","adult_category":"","game_id":"most_likely_to","prompt_kind":"nomination","maturity_bucket":"teen","targeting_type":"ALL_PLAYERS","min_eligible_pairs":0,"allowed_relationships":["any"],"prohibited_relationships":[],"physical_contact_type":"none","romantic_contact":false,"requires_mutual_willingness":false,"primary_mood":"funny","mood_tags":["funny"],"intensity":2,"topic_tags":["ferry"],"concept_family":"w06_ferry_seagull_truce","localizations":{"en":"Who is most likely to open peace talks with the seagull eyeing their ferry chips?"},"options":{"en":[]},"batch_id":"stage5_w06_comedy","pack_version":"agent-s5"}
```
Key prefixes: comedy `com`, thrill `thr`, relationships `rel`, social `soc`, mechanics `mec`; numbers 001-200.
`concept_family`: starts with your wave id, names the specific idea, unique in your shard, under 48 characters.

(game_id, prompt_kind) pairs: truth_or_dare (truth|dare), never_have_i_ever statement, most_likely_to nomination,
would_you_rather dilemma, this_or_that binary, rapid_fire rapid, five_second_rule five_second, hot_seat hot_seat,
wrong_answers_only wrong_answer, finish_the_sentence sentence, two_truths_and_a_lie theme, friendship_test preference.
`options.en` needs 2-4 options for would_you_rather, this_or_that, friendship_test; otherwise [].
`five_second_rule` needs "timer_hint_seconds": 5.

targeting_type: INDIVIDUAL, PAIR, MULTI_PAIR, SUBGROUP, ALL_PLAYERS, TEAM, COUPLE_VS_COUPLE.
MULTI_PAIR and COUPLE_VS_COUPLE: min_eligible_pairs 2, group_size_min 4.
Placeholders (only these): {player_name} {target_name} {partner_name} {sibling_name} {friend_name}
{couple_1_player_1} {couple_1_player_2} {couple_2_player_1} {couple_2_player_2} {selected_subgroup}
Relationships: any, friends, best_friends, partners, spouses, siblings, parent_child, child_parent, relatives,
colleagues, acquaintances, unspecified.

Mood must fit the game:
truth_or_dare any mood except competitive; never_have_i_ever no chaotic/competitive/wholesome;
most_likely_to no deep/nostalgic/icebreaker; would_you_rather no competitive/nostalgic/icebreaker;
this_or_that: funny chaotic romantic spicy competitive nostalgic icebreaker wholesome;
rapid_fire: funny reckless savage chaotic competitive romantic spicy icebreaker;
five_second_rule: funny chaotic competitive awkward reckless savage icebreaker;
hot_seat: funny savage reckless deep mysterious awkward romantic spicy;
wrong_answers_only: funny chaotic savage reckless awkward spicy;
finish_the_sentence: funny chaotic savage romantic awkward deep wholesome nostalgic;
two_truths_and_a_lie: funny mysterious awkward nostalgic chaotic icebreaker deep;
friendship_test: funny wholesome nostalgic icebreaker savage awkward.

## Exact allocation per shard (200 rows)
| content_pack | maturity_bucket | rows |
| core_20k | normal | 32 |
| core_20k | teen | 64 |
| core_20k | adult | 64 |
| adult_relationship_5k | adult | 40 |

## Hard rules (the importer rejects violations)
- normal: intensity 1-2; never spicy, romantic or reckless.
- teen: intensity 1-3; never spicy. No alcohol, dating pressure or sexual content.
- adult_relationship_5k: maturity adult, adult_category one of couple_romantic_questions, romantic_dares_kissing,
  multi_couple_challenges, couple_vs_couple_competitions, relationship_compatibility, bold_relationship_questions,
  mixed_group_relationship, romantic_memories, creative_couple_activities.
- core_20k adult adult_category (or ""): bold_personal, romantic_flirting, dating_experiences, couple_challenges,
  funny_adult, multi_couple_group, deep_intimate, awkward_confessions.
- Any 5K card, adult romantic/spicy card, romantic_contact card or contact card:
  prohibited_relationships includes siblings, parent_child, child_parent, relatives; allowed_relationships
  names specific non-family types (never "any").
- Contact (light, hug, forehead_cheek_kiss, lip_kiss): requires_mutual_willingness true. Hug and kiss text must
  say optional/skip/decline, no countdown; cheek kiss intensity 4+, lip kiss intensity 5; MULTI_PAIR text says
  "within each couple". Contact stays rare.
- No coercion, humiliation, danger, illegal acts, real-person secrets, private phone content or forced disclosure.
  Performances and disclosures are voluntary; fictional fallback where a true story is asked of teens.
- A timer only where speed is the fun, and the text and timer_hint_seconds agree.
- Scoring or competition cards say who wins and how a tie is settled.

The safety filter matches single words, so innocent text can be rejected ("fire" in "rapid fire",
"climb out", "loser"). Reword; never work around the filter.
friendship_test is rejected in the adult bucket. two_truths_and_a_lie text needs a "two/lie/bluff" cue.

## Self-check before you finish (required)
From the repository root:
```
backend/.venv/Scripts/python.exe content/authored/stage5_checkpoint.py {total} --shard {role}
```
Fix every finding, and every allocation mismatch. Then read
`content/authored/reports/advisory_s5_{wave}_{role}.json`: for each entry, if it is the same idea as the
`near_text` card, write a genuinely new card (rewording is not enough). Re-run until findings=0.
Finish with one line: rows, valid, findings, advisory entries left and why they are distinct.
