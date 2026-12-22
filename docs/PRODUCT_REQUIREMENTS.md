# After Hours — Product Requirements Document (PRD)

## 1. Vision & Audience
**After Hours** is a mobile-first responsive web application and installable PWA for relationship-aware social party games. Target audiences: college students, teenagers, adults, friend groups, couples, siblings, families, and mixed-relationship gatherings.

## 2. Core Differentiators
1. **Relationship-Aware Personalization:** Pairwise directional/reciprocal relationships (`friends`, `best_friends`, `partners`, `spouses`, `siblings`, `parent_child`, `relatives`, `colleagues`, `acquaintances`, `unspecified`) filter and bind prompts safely. Unknown relationships default to universal prompts only.
2. **12 Complete Games + Mixed Rotation:** Single-game or compatible multi-game sessions with sequential, random (anti-repeat), weighted, or manual rotation and finite or unlimited rounds.
3. **Zero-Friction Reuse:** Returning hosts reuse saved players, relationships, groups, and configurations in seconds; casual guests play immediately without forced signup.
4. **Deterministic gameplay and native agent authoring.** Gameplay, scoring, turn fairness, and safety filters use deterministic code. English drafts use native creative agents and independent editorial review.

## 3. Non-Negotiable Constraints
- **Content Quotas (Release Gate):** 15,000 unique approved canonical templates (2,400 Normal, 4,800 Teen, 4,800 Original Adult 18+, 3,000 Additional Advanced Adult Relationship Expansion; revised 2026-12-22) in conversational English.
- **Adult Relationship & Physical Contact Scope:** Rich 18+ bold, flirting, dating, kissing, couple-specific, multi-couple, and couple-vs-couple content; physical-contact dares always optional with mutual willingness, never coerced, and never bound to siblings/family.
- **Safety & Anti-Repetition:** Strict age & maturity ceiling (if a minor joins an active adult session, immediately invalidate adult eligibility), zero same-session master template or semantic cluster repetition, discreet penalty-free skip/decline without revealing private boundaries, and no permanent retention of intimate answers.
- **Accessibility & UX:** WCAG 2.2 AA, dark-first palette (`#0D0D14` base) + light theme, 320px–1920px+ viewports, 44px touch targets, reduced motion support.
