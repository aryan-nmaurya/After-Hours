# After Hours authoring and gameplay

The Python retrieval engine and TypeScript offline mechanics run gameplay deterministically with zero runtime LLM calls. Authored English cards use [agent authoring briefs](../content/staging/AUTHOR_BRIEF.md), are imported with `manage.py import_authored_jsonl` after local deterministic validation, and are tracked in a resumable source manifest. Independent editorial review and restricted human playtesting precede approval. The project has no paid generation or model-evaluation pipeline.
