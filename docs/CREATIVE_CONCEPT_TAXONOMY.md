# After Hours — Creative Concept Taxonomy

Implemented in `backend/apps/intelligence/taxonomy.py` (`CREATIVE_CONCEPT_TAXONOMY`) to prevent structural cloning across 25,000 templates.

## 26 Core Concept Families
1. `real_life_social_situations` — Group chats, trips, awkward party habits.
2. `unexpected_hypotheticals` — Vivid oddly specific what-if setups.
3. `social_observations` — Humorous calls on unspoken habits in the room.
4. `creative_confessions` — Low-harm admissions with comedic payoff.
5. `improvisation` — Live 15-second verbal riffs, pitches, or role-plays.
6. `storytelling` — Cliffhanger anecdotes & origin exaggerations.
7. `acting_performances` — Soap-opera monologues, mime, dramatic re-enactments.
8. `quick_thinking` — Beat-the-clock spontaneous creativity.
9. `playful_debates` — Passionate two-sided absurd arguments.
10. `predictions` — Predicting who breaks, forgets, or shines first.
11. `friendly_roasting` — Witty teasing of harmless contradictions.
12. `relationship_chemistry` — Inside signals, flirty timing, unspoken tension.
13. `couple_competitions` — Head-to-head couple compatibility or affection races.
14. `team_competitions` — Pairs or squads scheming against rival teams.
15. `group_dilemmas` — Shared trade-offs sparking group consensus vs chaos.
16. `mystery_suspense` — Hidden motives, twists, unmasked bluffs.
17. `hidden_information` — Secret targets, whispered instructions, asymmetric clues.
18. `bluffing` — Deadpan lies and believable tall tales.
19. `guessing` — Reading a friend or partner under scrutiny.
20. `memory_activities` — Shared trip lore, college/school throwbacks.
21. `reverse_questions` — Defending why the group nominated you.
22. `unexpected_comparisons` — Metaphors comparing friends to red flags or snacks.
23. `personality_challenges` — Calling out hyper-specific texting/social quirks.
24. `fictional_scenarios` — Mock courtroom trials, heists, sitcom episodes.
25. `creative_restrictions` — Answering under funny linguistic constraints.
26. `surprise_twists` — Mid-prompt role flips changing who is spotlighted.

`extract_opening_pattern` tracks leading 4-word normalized stems (`opening_pattern`) so concept planners rotate away from repetitive starters (`"would you rather"`, `"who is most likely"`).
