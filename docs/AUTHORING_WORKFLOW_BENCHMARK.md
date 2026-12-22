# Authoring workflow benchmark (2026-12-22)

**Result: the optimised workflow is far cheaper and repeats less, but writes clearly worse cards.
Do not use it as it stands.**

## What was tested
200 new cards: three authors, lean agent type, a 6-7k-token pack each, every card assigned a setting and a
"twist" before writing, authors writing only `number|text|options`, checks by `content/authored/compact.py`.
Compared with wave 6 (five authors, previous workflow, before any editorial review) and wave 4 (already in the
database). The benchmark cards are in `content/authored/batches/bench/` and are **not imported**.

## Tokens per 200 cards (from agent transcripts)
| | Previous (mean of 5 wave 6 authors) | Optimised (sum of 3 authors) | Change |
|---|---:|---:|---:|
| Output tokens | 101,392 | 21,217 | -79% |
| Cache-read tokens | 1,636,548 | 295,755 | -82% |
| Cache-write tokens | 201,767 | 99,492 | -51% |
| Fixed context before any work, per agent | ~53,000 | ~10,000 | -81% |

The "180,000-250,000 tokens" seen earlier was each agent's final context size. Causes: ~53k fixed overhead
(tool, skill and instruction lists) re-sent on every one of 10-19 turns; 450-600 output tokens per card, mostly
repeated JSON metadata and reasoning; and large reads of code, briefs and check output.

## Blind quality comparison
One independent judge, 59 cards from each source, shuffled, origin hidden, strict 1-10 scale.

| | Optimised | Wave 6 (unreviewed) | Wave 4 |
|---|---:|---:|---:|
| Accept as is | 15 (25%) | 42 (71%) | 38 (64%) |
| Needs rewrite | 40 | 17 | 21 |
| Reject | 4 | 0 | 0 |
| Mean score | 4.05 | 5.68 | 5.39 |
| Scored 8 or higher | 0 | 4 | 0 |
| Judge flagged as repeat | 2 (3%) | 8 (14%) | 24 (41%) |
| Registry collisions at 0.40+, all cards | 5/200 (2.5%) | 137/1000 (14%) | 380/1000 (38%) |

The registry figure favours the optimised set, whose authors had to clear it. The judge's repeat flags do not.

## Why quality fell
The forced setting and twist produced contrived cards: the judge's main complaint was a decorative or random
setting bolted onto a simple prompt, which lengthens the read and confuses play.

## Keep / drop
- **Keep:** lean agent type, one-line-per-card writing and review formats, registry collision check, packs
  instead of repository reading.
- **Drop:** assigning a setting and twist to every card.
- **Untested:** the compact format with authors choosing their own concept. It needs its own small benchmark
  before anyone relies on it.

## Limits
One model judging model-written cards, 59 per source, no human playtest. Treat scores as editorial hypotheses.
The judge's mean of 5-6 for existing cards suggests much of the library is closer to filler than to the
rubric's 9-10 target; only playtesting can confirm that.
