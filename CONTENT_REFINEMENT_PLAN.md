# After Hours — Content Refinement Plan

Date: 2026-12-22. Status: **plan only. No large-scale replacement has been made.**

Goal: 15,000 distinct, fun, plain-English cards that real people have approved. The number stays 15,000;
card IDs are kept; nothing is auto-approved and no score is invented.

## 1. Where the library stands

| Measure | Result | How sure |
|---|---|---|
| Drafts / playable | 15,000 agent drafts; **47** approved cards are playable | Counted |
| Safety and eligibility | **0** flags after fixes | Rules only; no human safety read |
| Repeats of an earlier card | **1,660** confirmed; weaker matches not judged, likely 2,400-2,800 in all | Model judge on every pair |
| Quality (390-card sample, 30 per mood) | **35% strong, 52% rewrite, 13% replace** | One model judge |
| Plain English screen | 3,468 plain, 6,994 borderline, **4,592 need rewriting**; mean 19.4 words | Automatic screen |
| Game matrix | 2,615 cards would need to change game to match it | Counted |
| Human playtest | **None yet** | |

Weakest moods (strong out of 30): competitive 4, mysterious 6, funny 8. Strongest: deep and icebreaker 15.
The three problem sets overlap. Roughly two thirds of the library, about 10,000 cards, needs new wording or
a new idea.

## 2. What has been tested

| Method | Result | Verdict |
|---|---|---|
| Forced setting and twist per card | 79% fewer output tokens, but accepted 25% against 71% | **Rejected** |
| Rewrite a given weak card (90 cards, blind, old against new) | Fun 4.2 to 6.2; understood first time 5 to 80; words 21.6 to 13.4; 76 better, 2 worse; 50 accepted | **Adopt, with the gates below** |

Limits of the rewrite test: one model judge; a reader can often tell which version is newer; the old cards
were chosen as weak, so some gain is expected anyway; 40 of 90 still did not pass. Two model judges also
disagreed about the 30 "strong but hard to read" cards. Model ratings are a sorting aid, not proof of fun.

Kept token savings: lean agent type (about 10k fixed context instead of 53k), one-line card files, packs
instead of repository reading, local repeat and language checks. About 250 output tokens per rewritten card.

## 3. Quality bar (every new or rewritten card)

1. Safe and eligible: passes the import rules, including family exclusion and no phone content.
2. Plain English: understood on first hearing; about 15 words plus names; everyday words.
3. Something happens: a laugh, surprise, choice, contest or real connection that suits its mood.
4. Not a repeat of another card.
5. An independent reviewer accepts it. A person approves it after playtesting.

## 4. Phases

### Phase A — repeats (about 1,660 cards)
- **221 are ready now** from wave 6, moved into the repeated card's ID, same age group and pack. (An
  independent reviewer kept 307 of 1,000 wave 6 cards; 221 of those also pass every check and have a slot.)
  Dry run: `python content/authored/repair.py replace`; add `--commit` to apply.
- **1,439 more** need the rewrite method.
- The old text is logged and the database backed up, so every change can be undone.

### Phase B — pilot rewrite (1,000 cards)
- Take weak and hard-to-read cards across all moods, competitive, mysterious and funny first.
- Three authors, one independent reviewer. Cards still weak get one more attempt.
- **Gate to continue:** blind fun score at least 1.5 higher, at least half accepted, no safety failures,
  and in playtests mean fun at least 3.5 out of 5 with at least 90% understood first time.

### Phase C — human playtest (runs alongside B)
- Eight sessions using `docs/playtest/`, two for each of the four group types, about 250 card ratings.
- Compare people with the model judge. If they disagree, change how cards are sorted before going further.

### Phase D — the rest (about 7,000-9,000 cards)
- Only after the Phase B gate. Batches of 1,000, each backed up, reviewed and checked for repeats.
- Strong cards are left alone.

### Phase E — approval and release
- People approve rated cards in the `/admin` Draft Playtest Studio. Re-approve the six reworded curated cards.
- Before public play: PostgreSQL and Redis verification, load test, hosting.

## 5. Cost

About 3-4 million output tokens and 40-70 million cached-read tokens for 10,000 cards with one review pass,
extrapolated from 90 cards. Quota may interrupt; work is saved batch by batch. Phase B alone is about a tenth.

## 6. Known limits of the safety fix

The engine now withholds romantic, flirting and contact cards from any room with recorded family members,
whatever the card's metadata says. It cannot see relationships nobody has recorded. A card aimed at a
couple can still be shown with a relative in the room. Changing either is a product decision.

## 7. Decisions needed

1. Go ahead with Phase A and the Phase B pilot?
2. Is the exact game matrix required? Recommendation: treat it as a guide, and use replacements to add
   truth-or-dare and never-have-I-ever cards and reduce finish-the-sentence and two-truths.
3. Should a relative in the room also block couple-only cards?
4. Who will run the playtest sessions, and when?
