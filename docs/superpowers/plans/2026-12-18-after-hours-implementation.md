# After Hours — Implementation Plan

> **For agentic workers:** Follow strict TDD (`test -> fail -> minimal code -> pass -> refactor`) and verify each module before advancing.

**Goal:** Build the complete **After Hours** relationship-aware social party game platform (Django/DRF/Channels/Celery backend, Next.js/TypeScript PWA frontend, 12 deterministic game engines with Python/TS parity, Gemini generation/dedup/review pipeline, and responsive UI).

**Tech Stack:** Python 3.14, Django 5, DRF, Channels, Celery, Pydantic v2, `google-genai`, pytest; Node 24, Next.js 15/16 App Router, TypeScript, Tailwind CSS v4, Motion, Zustand, TanStack Query, React Hook Form + Zod, Vitest, Playwright; Docker Compose (PostgreSQL 16, Redis 7, Nginx).

**Specs:** `docs/*.md`, `docs/games/*.md`, `MASTER_IMPLEMENTATION_PLAN.md`

## Global Constraints
- Product name: **After Hours**
- Exact quota matrix: 20,000 templates (4,000 Normal / 8,000 Teen / 8,000 Adult) × 3 locales (`en`, `hi`, `hinglish`) = 60,000 localizations; do not count drafts/pilot fixtures toward the 20K/60K gate.
- Hard safety: most restrictive participant sets age/maturity ceiling; unknown age -> Normal; no romantic bindings for siblings/parent_child/relatives; no compulsory proof or skip penalty; private answers excluded from permanent history/public broadcasts.
- 320px–1920px+ responsive support, WCAG 2.2 AA, 44px touch targets, dark-first (`#0D0D14`) + light theme.

## Review Focus (High-Risk Failure Modes to Pin with Tests)
1. **Adult Mode + Teen-Exclusive vs Compatible Content:** Verify Adult sessions allow compatible Normal/Teen prompts (`maximum_age_if_applicable IS NULL`) like `friendship_test` while strictly excluding minor-only prompts, and any single `teen`/`unknown` player caps the session below `adult`.
2. **Romantic Relationship Isolation:** Verify `partners`/`spouses` prompts never bind to `siblings`, `parent_child`, `relatives`, or `unconfirmed` pairs even if other players in the same session are partners.
3. **Private State Leakage:** Verify `Two Truths and a Lie` (`lie_index`), `Friendship Test` (`secret_answer`), and private votes are stripped from `/api/v1/sessions/{id}/`, TV display, and WebSocket broadcasts until `REVEAL`.
4. **Optimistic Concurrency & Idempotency:** Verify stale `expected_revision` returns `409 REVISION_CONFLICT` and replayed `idempotency_key` returns the exact prior result without double-advancing turns or scores.
5. **Gemini Failure & Quarantine Isolation:** Verify gameplay continues seamlessly when Gemini circuit breaker is open or `GEMINI_API_KEY` is unset, and generated `draft` prompts are never returned by `QuestionSelector`.

## Vertical Slices
1. **Foundation & Infrastructure:** Backend Django project + virtual env + health check + pytest; Frontend Next.js App Router + Tailwind v4 + design tokens + Vitest; `infra/docker-compose.yml` + `.env.example`.
2. **Accounts, Players, Relationships & Groups:** Cookie-backed guest workspace + full account auth + export/delete; `PlayerProfile`, `PlayerRelationship` bulk reciprocal/directional graph, `SavedGroup` + tests.
3. **Content Schema, Eligibility Engine & Pilot Fixtures:** `GameDefinition`, `QuestionTemplate`, `QuestionLocalization`, `QuestionExposure`, `ContentReview`, `ContentReport`, deterministic `QuestionSelector` + placeholder binding/escaping + curated multi-locale pilot fixtures across all 12 games × 3 modes × 3 locales.
4. **All 12 Game Engines + Parity Vectors:** Canonical Python + TypeScript engines for all 12 games + `docs/games/parity_vectors.json` verified identically by `pytest` and `vitest`.
5. **Session Engine, History, Multiplayer & TV Display:** Full session & round state machine, rotation (`single|random|sequential|weighted|manual`), fairness counters, pause/resume/replay, Channels WebSocket room consumer + scoped participant tokens + TV projection.
6. **Gemini Intelligence & Admin Review Pipeline:** `google-genai` structured gateway with circuit breaker/budget/rate limit, SimHash/shingle semantic deduplicator, safety validator, resumable `GenerationJob` service & management command, Admin review/coverage APIs.
7. **Frontend Pages, PWA & Admin Console:** Home, Games Library, Players & Relationships, Groups, Setup Wizard (6-step + autosave + quick-replay), Gameplay Stage (all 12 game UIs + Privacy Handoff + timer + offline classic fallback), History, Settings, Multi-device Room & TV Display, Admin Content Console, PWA manifest & service worker.
8. **Verification & QA:** Full `pytest`, `vitest`, `next build`, Playwright responsive (320–1920px) & E2E & accessibility checks, and final `IMPLEMENTATION_STATUS.md` update.
