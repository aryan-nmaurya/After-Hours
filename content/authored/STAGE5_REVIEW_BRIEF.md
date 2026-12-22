# Stage 5 independent editorial review brief

**Mandatory:** the plain English gate in `docs/QUESTION_QUALITY_SCORING_RUBRIC.md`.

You did not write these cards. Review one wave of five shards in
`content/authored/batches/stage5_25000/{wave}_{role}.jsonl` using `docs/QUESTION_QUALITY_SCORING_RUBRIC.md`,
`docs/CONTENT_SAFETY_POLICY.md` and the rules in `content/authored/STAGE5_AUTHOR_BRIEF.md`.
No external LLM APIs. Do not import into the database.
Other agents share the session scratchpad: put helper scripts in your own subfolder there.
Also check for slot copying: compare cards with the same number in the previous wave's shard; the same
situation, action and payoff with new nouns is a duplicate even when the wording scan misses it.
If you replace more than about 100 cards, say so: a second reviewer will then check your replacements.

1. Run `backend/.venv/Scripts/python.exe content/authored/stage5_checkpoint.py {total}` (dry run). It writes
   `content/authored/reports/advisory_s5_{wave}.json`: cards whose wording is close to another card.
2. Judge every advisory entry. Same situation, action and payoff = conceptual duplicate, even if reworded:
   replace the card in THIS wave with a genuinely new idea (never edit the older card).
3. Read at least 30 cards from each shard spread across the whole file (150 or more in total), looking for:
   not fun or nothing happens at the table, unclear action or finish, unsafe or coercive wording, wrong
   maturity or relationship eligibility, mood or timer mismatch, premises repeated across shards, stuffed
   adjectives. Fix what fails. If one defect recurs, search all five shards for it and fix every case.
4. Keep canonical_key, content_pack, maturity_bucket and the per-shard allocation unchanged. Replacement
   cards keep valid metadata.
5. Re-run the dry run until it reports no findings.
6. Write `content/authored/reports/stage5_{total}_editorial.json`:
```
{"wave":"w05","reviewer":"independent native agent","advisory_judged":0,"sampled":0,"revised_keys":[],
 "batch_sha256":{"w05_comedy.jsonl":"<sha256 of the final file>", "...":"all five"},
 "unresolved_flags":[],"notes":"short, honest judgment including remaining weaknesses"}
```
Compute sha256 after your last edit. Put anything you could not fix in unresolved_flags; never leave it empty
just to pass. These are editorial judgments, not playtest results: give no invented scores.
Finish with a short summary: what you replaced, what recurs, and how good the wave is in your honest view.
