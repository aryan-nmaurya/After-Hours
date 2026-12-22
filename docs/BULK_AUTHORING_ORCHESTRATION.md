# English native-agent authoring

The library target is 15,000 distinct English master templates (revised 2026-12-22; bulk authoring is stopped and new cards only replace rejected or repetitive ones), covering across 12 games, 13 moods, seven targeting types and five intensity levels. Allocation: 2,400 Normal, 4,800 Teen, 4,800 Adult and 3,000 advanced adult relationship cards. Use the existing game and relationship metadata and retain canonical IDs through rewrites.

## Specialist briefs

| Specialist | Brief |
| --- | --- |
| Comedy | Write bits the table can react to. Use a recognizable detail, an unexpected payoff, and room for a comeback. Keep roasts playful. |
| Thrill | Build playful stakes through choosing, bluffing, performing or competing. Give the table a legible outcome and keep physical and social risk low. |
| Relationship | Write differently for best friends, acquaintances, classmates, siblings, families, couples, multiple couples and mixed tables. Use real shared habits and roles where eligible. Keep intimacy voluntary and private. |
| Social Connection | Give people a short, specific invitation to share a memory, reveal a harmless surprise or appreciate someone. Welcome playful and meaningful answers. Leave disclosures optional. |
| Game Mechanics | Make the action, participants and finish clear. Vary guessing, debating, voting, partner sync, teams and all-player turns. Set timers only when speed is part of the fun. |

Every card must pass the plain English gate in [the rubric](QUESTION_QUALITY_SCORING_RUBRIC.md): understood on first
hearing, everyday words, about 15 words or fewer plus names, and still surprising and fun.

## Mood outcomes

| Mood | Experience |
| --- | --- |
| Funny | Relatable setups with a payoff the room can react to |
| Reckless | Voluntary social boldness |
| Savage | Clever, friendly roasting and comebacks |
| Romantic | Affection, chemistry and recognizable relationship moments |
| Spicy | Adult flirtation with optional, mutually willing participation |
| Awkward | Harmless social discomfort and recognition |
| Deep | Meaningful voluntary stories and connection |
| Chaotic | Unexpected performances and group reactions |
| Competitive | Clear, friendly stakes and satisfying outcomes |
| Wholesome | Appreciation and warmth |
| Nostalgic | Specific shared memories and amusing past experiences |
| Icebreaker | Easy participation and a surprising discovery |
| Mysterious | A puzzle, secret fictional premise or satisfying reveal |

## Checkpoint and review

Write short conversational English directly in JSONL. Keep `localizations.en` and `options.en` for compatibility with the master-template importer. Provide metadata for the real mechanic and eligible participants. Review across shards for repeated premises as well as paraphrases.

Use native agents, divide work by role, and adjust the number of concurrent shards to available quota. Save each completed shard before starting the next. Run the deterministic importer in dry-run mode against the current library before sequential imports. It checks canonical keys, safety, game and placeholder rules and global semantic uniqueness. Keep source and validation reports so checkpoints can resume. The importer stores drafts in human review pending with an empty quality score. Keep an independent blind editorial pass and use the restricted playtest studio before human approval. External LLM calls are disabled.
