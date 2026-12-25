# After Hours — Playtest Facilitator Guide

## Goal
Collect **honest, real-world** feedback from **at least 3 different groups** before promoting `v1.2.0` from prerelease to stable public release.

Recommended groups:
1. **Friends who regularly play party games** (benchmark laughter, pace, replayability).
2. **New players unfamiliar with After Hours** (test zero-tutorial onboarding & turn clarity).
3. **Couples / verified adult group (18+)** (test Adult, Romantic, Spicy, Couple-vs-Couple, consent notices).
4. **Mixed-age / family group** (verify safety caps automatically block 18+ and Spicy cards).

## Rules for the Facilitator
- **Do not explain the app first.** Watch if players can start a game, understand whose turn it is, and read questions aloud without help.
- **Do not record private answers.** Use [PRINTABLE_PLAYTEST_SHEET.md](PRINTABLE_PLAYTEST_SHEET.md) and [feedback_log_template.csv](feedback_log_template.csv).
- **Note hesitation.** Any pause to ask *"what does this word mean?"* or *"whose turn is this?"* counts as friction.

## Release Gate Targets
- **≥ 95%** of questions understood on the first read (no vocabulary questions).
- **≥ 90%** of game instructions understood without help.
- **0** safety / age-gating / relationship-protection failures.
- **≥ 4.0 / 5** average fun & replayability across groups.

## How to Triage Findings (Phase 5)
| Priority | Definition | Action |
|---|---|---|
| **P0** | Crash, stuck round, safety/age leak, or private answer leak before reveal | Block release — fix immediately |
| **P1** | Turn confusion, repeated vocabulary confusion, or broken Multi Phone sync | Fix before stable `v1.2.0` |
| **P2** | Minor polish, weak joke, or one-off taste preference | Batch for future update (do **not** rewrite based on a single person's dislike; look for repeated patterns) |
