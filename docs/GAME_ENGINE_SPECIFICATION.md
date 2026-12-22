# After Hours — Game Engine Specification

## 1. Engine Interface Contract
Implemented identically in Python (`backend/apps/games/engines/base.py`) and mirrored in TypeScript (`frontend/features/games/engines/base.ts`):
`validate`, `initialize`, `create_round`, `allowed_actions`, `apply_action`, `complete_round`, `can_switch`, `results`.

## 2. Relationship Targeting & Decline Support
- All 12 core games integrate with the centralized `QuestionRetrievalEngine` and `MoodOrchestrationEngine` (`INDIVIDUAL`, `PAIR`, `MULTI_PAIR`, `SUBGROUP`, `ALL_PLAYERS`, `TEAM`, `COUPLE_VS_COUPLE`) cleanly across Single, Mixed, and Surprise mood modes without altering core game mechanics inappropriately.
- Every round supports penalty-free `skip` AND discreet `decline` (for physical-contact / sensitive challenges), which records the declined `template_id` and optional `contact_type` in session exclusions so declined challenges are never repeated.

## 3. Private State Isolation
`RoundState.private_state` is stripped from public/TV projections until `REVEAL` and cleared on round completion.
