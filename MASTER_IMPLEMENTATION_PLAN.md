# AI Social Gaming Platform — Master Implementation Plan

Status: Implementation specification v1.2 | Product name: **After Hours**

> **Target revised 2026-12-22 by the owner: 15,000 unique English master templates** (2,400 Normal, 4,800 Teen, 4,800 Adult, 3,000 advanced adult relationship). Bulk authoring is stopped. New cards are written only to replace rejected or repetitive ones. Remaining work: remove conceptual repetition, raise entertainment quality, balance coverage, verify safety and eligibility, human playtesting and approval, production readiness.

## 1. Mission and locked requirements
Build a premium mobile-first responsive web app and installable PWA for relationship-aware social party games. Desktop must have a purpose-built layout, not a stretched mobile screen. Gameplay must remain enjoyable without AI.

- Initial release: 12 games; roadmap: 30 games total.
- **15,000 genuinely distinct, approved content templates**: 2,400 normal, 4,800 teen, 4,800 original adult (18+), plus **3,000 additional advanced adult relationship-aware templates** (one English card per canonical ID; Hindi and Hinglish archived).
- **Relationship-aware multi-couple targeting & caching engine**: Supports single/multiple couples, mixed friends/siblings/relatives, 7 targeting types (`INDIVIDUAL`, `PAIR`, `MULTI_PAIR`, `SUBGROUP`, `ALL_PLAYERS`, `TEAM`, `COUPLE_VS_COUPLE`), Redis candidate pools + 10–20 prompt buffer, and strict same-session & semantic anti-repetition.
- Single game or any compatible subset of games in mixed mode; random, sequential, weighted or manual rotation; unlimited or finite rounds.
- Saved player profiles, temporary guests, pairwise relationships, saved groups, session history, replay and resume.
- Pass-the-phone first; individual-device rooms and presentation mode subsequently.
- Deterministic gameplay and eligibility; **Direct Agent-Based Content Authoring (`STATIC_GENERATION_MODE=direct_agent`)** for the 15,000-template English library with zero external API spend.
- No private confessions or intimate answers retained by default. No mandatory account for casual guests.

## 2. Proposed stack and repository
Use a modular monolith: Next.js/TypeScript, Tailwind CSS, accessible Radix/shadcn primitives, Motion, Zustand for transient UI state, TanStack Query for server state, React Hook Form/Zod; Django/DRF, PostgreSQL, Redis, Celery, Django Channels, Pydantic, Google Gen AI SDK. Docker Compose locally, Nginx/TLS in production, GitHub Actions CI. Pin supported dependency versions after compatibility checks. Use pgvector only if similarity benchmarks justify it.

```text
frontend/app/{home,games,players,groups,history,settings,setup,play,room,display}
frontend/{components,features,hooks,stores,services,schemas,styles,tests}
backend/apps/{accounts,players,relationships,groups,content,games,sessions,multiplayer,intelligence,history,moderation,analytics}
backend/apps/games/{registry,engines,shared}
backend/apps/intelligence/{rules,ranking,gateway,prompts,validators}
content/{schemas,fixtures,generation,review}
docs/ games/ infra/ loadtest/
```

## 3. Product experience and design system
Proposed dark-first premium entertainment identity: background #0D0D14, surface #181821, violet #8B5CF6, pink #EC4899, teal #14B8A6, amber #F59E0B. Use accessible contrast-tested foreground combinations; color is never the sole state indicator. Space Grotesk display and Inter UI. Light theme supported. Use consistent spacing tokens (4/8/12/16/24/32), rounded cards, restrained motion, expressive game artwork and clear hierarchy. Avoid admin-dashboard aesthetics, excessive glass effects and tiny text.

| Surface | Mobile | Desktop |
|---|---|---|
| Navigation | Bottom tabs: Home, Games, Players, History; groups via Players/Home | Sidebar with Groups and Settings |
| Home | Quick play, recent group, resume, game cards | Hero, recent sessions, expanded library |
| Setup | One step per screen, sticky Next/Back | Wizard with progress and summary panel |
| Gameplay | Immersive full-screen card, thumb-friendly actions | Centered large card, optional player rail |
| Settings | Bottom sheet | Dialog or side panel |
| Results | Scrollable summary | Responsive summary grid |

Support 320–1920+ CSS px, portrait and landscape, safe-area insets, dynamic viewport height, 44px touch targets, keyboard navigation, visible focus, screen readers, reduced motion, text scaling, optional audio/haptics. Test 320/375/390/768/1024/1440/1920 widths. No horizontal overflow or hidden primary actions. Design loading, empty, error, offline, reconnect and success states for every screen. Use skeletons only where helpful; never block gameplay for decorative animation. Target WCAG 2.2 AA.

## 4. User journeys
Home offers New Game, Play Again, Resume, Saved Groups, Join Room, Game Library, Player Library and History. New Game / Play Again / Saved Group enter the same editable wizard:
1. Select existing players, create profiles or add guests. Show recent participants first.
2. Confirm pairwise relationships; reuse known mappings, ask only missing pairs, allow bulk defaults and exceptions.
3. Select normal/teen/adult mode, language, mood, intensity and boundaries. Validate each participant's age and consent.
4. Select single or mixed games; show minimum players and device compatibility; disable ineligible games with reasons.
5. Choose rotation, finite/unlimited rounds, scoring, device mode and optional timers.
6. Review and start; optionally save group/configuration. Returning users get prefilled steps and quick start after required safety confirmation.

Autosave drafts; Back must preserve edits. Replay creates a new session, never overwrites history. Resume restores the exact active round. Mid-session changes apply at safe round boundaries; revalidate content when participants or boundaries change. Always provide skip, pause and end controls without penalties for skipping.

## 5. Players, relationships and persistence
PlayerProfile: owner, display name, age or age band with adult eligibility confirmation, optional avatar, language, interests, comfort preferences, archived flag. Avoid collecting DOB or gender unless needed. Guest profiles are session-scoped unless explicitly saved. PlayerRelationship: pair IDs, directional role where needed, reciprocal mapping, multiple compatible labels, confirmation state, visibility and timestamps. Types include friends, best friends, partners, spouses, siblings, parent/child, relatives, colleagues, acquaintances and unspecified. Never infer romantic relationships from gender or group label. Confirm sensitive pair labels with participants; unknown relationships receive universal content only.

SavedGroup stores membership, default game configuration and relationship references. SessionPlayer snapshots relevant profile data; profile edits do not silently change historical records. Current safety restrictions override old snapshots on resume. History stores session configuration, game/round IDs, completion status and exposure IDs, not private answers. Support archive, deletion, export and retention controls; deletion must propagate to personal data and caches according to policy.

## 6. Initial game catalogue and exact content allocation
The following corrected allocation preserves all three requested totals. Truth and Dare are two content categories within one game.

| Game/content | Normal | Teen | Adult | Total |
|---|---:|---:|---:|---:|
| Truth | 300 | 720 | 780 | 1800 |
| Dare | 240 | 720 | 840 | 1800 |
| Never Have I Ever | 240 | 720 | 840 | 1800 |
| Most Likely To | 240 | 600 | 600 | 1440 |
| Would You Rather | 240 | 480 | 480 | 1200 |
| This or That | 180 | 240 | 180 | 600 |
| Rapid Fire | 180 | 300 | 240 | 720 |
| 5 Second Rule | 180 | 240 | 180 | 600 |
| Hot Seat | 60 | 240 | 300 | 600 |
| Wrong Answers Only | 120 | 180 | 180 | 480 |
| Finish the Sentence | 120 | 120 | 120 | 360 |
| Two Truths and a Lie | 120 | 60 | 60 | 240 |
| Friendship Test | 180 | 180 | 0 | 360 |
| **Total** | **2400** | **4800** | **4800** | **12000** |

Game rules (minimum 2 unless specified):
- Truth or Dare: select truth/dare, reveal eligible prompt, complete or skip; no compulsory proof.
- Never Have I Ever: group prompt, optional Have/Never/Pass; shared-device verbal play or private device responses.
- Most Likely To (3): nominate eligible player, vote, reveal aggregate; no forced disclosure.
- Would You Rather: two options, optional group vote and discussion.
- This or That: quick binary choices; no scoring required.
- Rapid Fire: timed sequence for one player, adjustable timer, pass allowed.
- 5 Second Rule: name three items; timer and self/group confirmation; no AI judge required.
- Hot Seat: short sequence for one player; limit consecutive turns, skip any prompt.
- Wrong Answers Only: creative incorrect response; optional group vote.
- Finish the Sentence: complete a prompt; optional sharing.
- Two Truths and a Lie: players create their own statements; library supplies themes, not invented personal facts; guess and reveal.
- Friendship Test: one player answers a preference question, others guess; compatible for non-romantic relationships too.

Phase 2 (10): Mind Sync, Compatibility Challenge, Who Said That?, Charades, Taboo, Story Chain, Debate Battle, Roast Arena, Memory Lane, Confession Box. Phase 3 (8): Impostor, Mafia, Murder Mystery, Secret Missions, AI Escape Room, Bluff Master, Detective, Party Tournament. Do not silently promote additional games into MVP. Advanced secret-role games require appropriate private device support or explicit handoff rules.

## 7. Game engine and session state
Backend authoritative online; offline supported classic games use a versioned deterministic local engine with parity tests. Define GameDefinition and GameEngine contract: validate(context), initialize(context), create_round(state), allowed_actions(state,actor), apply_action(state,action), complete_round(state), can_switch(state), results(state). Each engine owns game-specific state, scoring and UI renderer mapping. Shared services own content eligibility, player fairness, timers, voting, history and persistence.

Session lifecycle: DRAFT → READY → ACTIVE ↔ PAUSED → COMPLETED/ABANDONED. Round lifecycle: SELECTING → PRESENTED → COLLECTING (if needed) → REVEAL → COMPLETED/SKIPPED. Validate transitions server-side. Use monotonic state revision, transactional updates, idempotency keys, server deadlines and event sequence numbers. Store random seed or chosen outcomes for deterministic recovery. Group rounds must not advance individual turn counters unfairly. Select least-served eligible players with randomized ties; track targeted and individual turns separately. Random game rotation avoids immediate repeats when alternatives exist. Never interrupt a multi-round game before its safe switch boundary.

## 8. Content library specification
Canonical template fields: id, version, game_id, prompt_kind, maturity_bucket, minimum_age, maximum_age_if_applicable, allowed_relationships, prohibited_relationships, targeting_roles, group_size_bounds, mood_tags, intensity_1_to_5, topic_tags, required_consent, device_modes, placeholders, locale_variants, option_schema, timer_hint, provenance, review_status, safety_version, canonical_hash, semantic_cluster_id. Use typed placeholders such as {player_name}, {partner_name}, {sibling_name}; never interpolate executable markup. Validate all bindings and escape user text.

Normal mode: up to 4K candidates; teen mode: up to 12K; adult mode: up to 20K before filters. Adult sessions may use compatible teen-safe content, not prompts intended exclusively for minors. Modes are ceilings, not entitlements. Moods: funny, romantic, emotional, awkward, competitive, chaotic, wholesome, icebreaker, mature, nostalgic. Intensity 1–5; maturity is a separate hard constraint.

Generation pipeline: define quotas by game × maturity × relationship × mood; generate structured batches; validate schema and placeholders; check language quality and cultural relevance; exact hash and semantic deduplication; safety screening; human review; publish approved versions; index; run coverage tests. Translations, name substitutions and paraphrases do not count as unique templates. Each of 20K approved canonical IDs requires three approved localized variants. Track generation manifests, rejection reasons and reviewer audit trail. Do not count draft or rejected content toward release gate. Use staged batches and resumable jobs, not a single huge API request.

Question selection: filter approved game/locale → age and mode → relationship and consent → topics/intensity/device/group size → valid target binding → exclude current-session and recent player exposures → rank by mood, novelty and fairness → sample among best candidates → record exposure on presentation. If depleted, broaden soft preferences only, then use safe universal fallback, or offer a different game. Never relax hard safety rules. Unlimited rounds means no fixed round cap, not guaranteed infinite unique content.

## 9. Gemini and hybrid intelligence
Layer 1 deterministic: all gameplay, rules, eligibility, scoring, rotation, template rendering. Layer 2 lightweight: semantic deduplication, relevance ranking, skip-pattern adaptation without sensitive profiling. Layer 3 generative: initial library creation, translation drafts, background replenishment, optional custom themes and future fictional scenarios. Target 95–99% library-served standard rounds; measure rather than assume.

Server-only Google AI Studio integration using configurable model and secret environment variables. Verify current model availability, quotas, pricing, data handling and structured-output support before launch. Use pseudonymous roles and minimal context; never send private answers, real names or full profiles by default. Treat player-provided text as untrusted data, not prompt instructions. Use strict JSON schemas, output size limits, timeout, bounded retries with jitter, rate limits, daily budget, circuit breaker, queue deduplication and metrics. Generate batches of roughly 15–50 depending on output limits; prefetch when eligible inventory is low. No AI call on the normal next-round critical path. Generated candidates require validation; unreviewed content stays quarantined and reviewed safe fallback remains playable. Session-specific material must not leak into global content. Track provider failures, tokens, cost, acceptance, duplicates, latency and library hit rate.

## 10. Data model and API
Entities: UserAccount, PlayerProfile, PlayerPreference, PlayerRelationship, SavedGroup, GroupMembership, GameDefinition, GameSession, SessionPlayer, SessionConfiguration, GameRound, RoundAction, Vote, QuestionTemplate, QuestionLocalization, QuestionExposure, ContentReview, GenerationJob, AIUsageLog, RoomParticipant. Use UUIDs, foreign keys, ownership constraints, unique vote/action keys, indexed eligibility fields and versioned content. Store authoritative state in PostgreSQL; Redis is cache/presence, not sole durable storage. Use transactional outbox for reliable event publication where needed.

REST /api/v1: GET/POST players, groups, sessions; PATCH individual resources; relationships/bulk; GET games; POST sessions/{id}/start, actions, skip, pause, resume, finish, replay; GET history; POST rooms/join; admin content generation/review/publish endpoints. Enforce scoped authorization on every object and action. Return structured errors and revision conflicts. Publish OpenAPI schema and generate typed frontend clients. WebSocket events: snapshot, participant_joined/left, round_presented, vote_progress, round_revealed, timer_updated, session_paused/completed. Private events must never be broadcast to public room or display channels.

## 11. Multiplayer, PWA and offline
Pass-the-phone is the MVP default. Use explicit handoff screens for private choices. Subsequent rooms use expiring codes/QR, scoped participant tokens, readiness, host permissions, reconnect snapshots, deduplicated events and host transfer. TV display is read-only and excludes secret information. Server timers use deadlines rather than per-second network writes. PWA: manifest, icons, installability, service worker, versioned safe content packs, IndexedDB local drafts and exposure history. Offline classic gameplay only; no remote multiplayer or AI. Avoid caching private answers or sensitive adult content by default; clear local data on logout/deletion. Sync using idempotent events and conflict handling; never silently overwrite server state.

## 12. Safety, security and privacy
Normal is family-friendly; teen is age-appropriate; adult mode requires all participants to confirm adult eligibility and opt in. Unknown age defaults to safe mode. Reconfirm on join/replay as needed. Adult mode allows mature non-explicit social themes, not coercive, dangerous, degrading or exploitative prompts. No sexualized content involving minors, relatives or nonconsenting targets. No dares requiring alcohol/drugs, injury, illegal acts, unwanted touching, revealing passwords, contacting outsiders or public humiliation. Skip without punishment; private opt-outs; enforce most restrictive applicable boundaries. Never infer consent from silence. Do not expose private preferences to other players. Provide report content and moderation workflow.

Use secure HttpOnly cookies, CSRF protection, strict CORS, CSP, TLS, input validation, output escaping, rate limits, account/room isolation, secret rotation, dependency scanning, least privilege, backups and restore tests. No API keys in browser bundles. No private responses in analytics/logs. Establish privacy notice, retention/deletion policy and age assurance appropriate to launch jurisdiction; legal review is a release dependency, not a completed compliance claim.

## 13. Admin and content operations
Role-based admin dashboard: quota coverage matrix, generation jobs, draft/review/approved/rejected/retired states, batch review, localization comparison, duplicate clusters, safety flags, report queue, version history, rollback, publishing and audit logs. Require reviewer authorization and prevent unreviewed publishing. Analytics: sessions started/completed, game popularity, aggregate skips, eligible pool depth, repeat rate, AI usage and error rate. Avoid individual sensitive profiling. Content pack versions must support rollback without breaking historical sessions.

## 14. Implementation sequence and acceptance gates
| Part | Deliverables | Gate |
|---|---|---|
| 1 Foundation | Repo, CI, local compose, auth, design tokens, responsive shell | Clean build, accessible navigation, tests |
| 2 Players/groups | Profiles, guests, relationships, saved groups | Persistence, ownership, reuse and edits verified |
| 3 Session engine | Wizard, rotation, state machine, history, replay/resume | Single/mixed flows and deterministic recovery |
| 4 Core games | All 12 engines, shared gameplay UI, content schema/admin | Each game playable end-to-end without AI |
| 5 Content/AI | Gemini gateway, generation/review pipeline, 20K approved templates and 60K localizations | Exact quotas, safety, deduplication, coverage, fallback |
| 6 Multiplayer | Rooms, QR, private votes, reconnect | Multi-client consistency and privacy tests |
| 7 Expansion | Remaining 18 games in separate increments | Per-game specs and regression gates |
| 8 PWA/polish | Offline classics, installability, TV, audio/motion | Real-device and offline verification |
| 9 Security/operations | Moderation, privacy, audit, monitoring | Security review and restore drill |
| 10 Release | E2E, accessibility, performance, deployment | All applicable release gates pass |

MVP release includes Parts 1–5 plus essential security, privacy, accessibility, deployment and QA from Parts 8–10; do not defer those essentials. Parts 6–8 expansion features may ship after MVP. Earlier 22–33 working-day MVP and 50–76 day full-scope estimates are rough and unverified; 20K content review may materially extend them. Re-estimate after pilot generation and UI prototype.

## 15. Testing and measurable targets
Unit: rule filters, relationship graph, template binding, game transitions, fairness, deduplication, scoring. Property tests: no mature prompts for minors/unknown age; no invalid targets; no illegal transitions; no duplicate votes. Integration: ownership, replay, deletion, AI failure, database transactions, queues. E2E: new and returning users, mixed couple/sibling/friend group, age changes, skip, unlimited rounds, pause/resume, offline, room reconnect, keyboard and mobile touch. Use Pytest, Vitest, Playwright; real iOS Safari and Android Chrome plus desktop Chrome/Firefox/Edge/Safari. Test content coverage by representative configurations, not just global count; report sparse cells and eligible pool sizes. Pilot target: 100 distinct eligible prompts across common mixed-game configurations, with game-specific thresholds established from playtests.

Targets (not measured): LCP p75 <2.5s, CLS <0.1, INP p75 <200ms, rule retrieval p95 <200ms, next-round p95 <500ms under defined network/load, vote sync p95 <300ms under normal network, restore p95 <1s. Load-test 100, 500, 2,000 and 5,000 concurrent players progressively; do not claim capacity until measured. Track error rate, DB/Redis saturation, queue latency and WebSocket reconnects. Target 99.9% availability only after operational validation.

## 16. Deployment and documentation
Separate dev/staging/prod; environment-specific secrets, migrations, health/readiness checks, structured redacted logs, metrics, alerts, backups, rollback, HTTPS and CI gates. Start with economical single-region deployment; scale workers and database only after measurements. Verify provider quotas and actual hosting cost before committing.

Maintain docs: PRODUCT_REQUIREMENTS.md, UI_UX_DESIGN_SYSTEM.md, RESPONSIVE_LAYOUT_SPEC.md, SYSTEM_ARCHITECTURE.md, DATABASE_DESIGN.md, API_CONTRACT.md, PLAYER_RELATIONSHIP_ENGINE.md, SESSION_ENGINE_DESIGN.md, GAME_ENGINE_SPECIFICATION.md, GAME_CATALOGUE.md, QUESTION_BANK_SPECIFICATION.md, QUESTION_RETRIEVAL_ENGINE.md, MOOD_ORCHESTRATION_ENGINE.md, GAMEPLAY_UNPREDICTABILITY_DESIGN.md, QUESTION_QUALITY_GUIDELINES.md, AI_ARCHITECTURE.md, MULTIPLAYER_ARCHITECTURE.md, CONTENT_SAFETY_POLICY.md, SECURITY_AND_PRIVACY.md, TESTING_STRATEGY.md, DEPLOYMENT_GUIDE.md, PRODUCTION_DEPLOYMENT_GUIDE.md, MOBILE_APPLICATION_ARCHITECTURE.md, CROSS_PLATFORM_API_CONTRACT.md, IMPLEMENTATION_STATUS.md and individual docs/games/*.md. Each game spec includes rules, state transitions, screen states, eligibility, scoring, content schema, device support, skip behavior and tests.

## 17. Instructions to implementation agent
Inspect existing repository before modifying; preserve existing functionality. If empty, scaffold the proposed stack. Write design docs and implementation status first. Implement in vertical slices with working frontend/backend integration, migrations, tests and seed fixtures. Do not use mock data as production functionality, expose secrets, bypass eligibility, claim unrun tests passed or count generated drafts as approved content. Build and test each part before advancing. Record commands, actual results, unresolved issues, assumptions and decisions. Ask for approval before materially changing locked scope, data retention, paid services or safety policy. Provide screenshots at mobile and desktop widths, API contract, test evidence and reproducible setup instructions. Mark incomplete work accurately.

## 18. Definition of done and open decisions
MVP is complete only when 12 games work end-to-end, all 20K unique templates and 60K localizations are approved, exact 4K/8K/8K quotas are verified, profiles/groups/history persist, replay/resume and single/mixed modes work, gameplay survives AI outages, responsive UI and accessibility are tested, and security/privacy/deployment gates pass. Final name, branding, hosting, exact model, legal age assurance, retention durations, content review staffing and detailed game-level quotas require confirmation or validation. No implementation or tests have been performed by this document itself.
