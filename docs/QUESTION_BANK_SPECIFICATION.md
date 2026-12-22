# After Hours — Question Bank Specification (15,000 English Templates, revised 2026-12-22)

## 1. Exact Release Quota Matrix

### A. Original Core Library (12,000 Templates)
- **Normal:** `2,400`
- **Teen:** `4,800`
- **Original Adult (18+):** `4,800` across 8 primary adult categories (`bold_personal`: 960, `romantic_flirting`: 720, `dating_experiences`: 720, `couple_challenges`: 720, `funny_adult`: 600, `multi_couple_group`: 480, `deep_intimate`: 360, `awkward_confessions`: 240).

### B. Dedicated Advanced Adult Relationship Expansion (3,000 Templates)
Tracked independently (`content_pack = 'adult_relationship_5k'`):
- Couple-specific romantic questions: `480`
- Romantic dares and kissing challenges: `360`
- Multiple-couple group challenges: `480`
- Couple vs couple competitions: `360`
- Relationship compatibility challenges: `300`
- Bold relationship questions: `300`
- Mixed-group relationship-aware questions: `360`
- Romantic memories and experiences: `180`
- Creative couple activities: `180`
- **Total Combined Library:** **15,000 unique canonical templates in conversational English.** Hindi and Hinglish rows are archived (`is_archived=True`) and excluded from active quotas.

## 2. Extended Metadata, Cross-Cutting Moods & Targeting Schema
Fields include `content_pack`, `adult_category`, `primary_mood` (from the 13-mood `MOOD_TAGS` catalogue), `mood_tags`, `mood_weights`, `surprise_eligible`, `entertainment_style`, `targeting_type` (`INDIVIDUAL|PAIR|MULTI_PAIR|SUBGROUP|ALL_PLAYERS|TEAM|COUPLE_VS_COUPLE`), `min_eligible_pairs`, `physical_contact_type` (`none|light|forehead_cheek_kiss|lip_kiss|hug`), `romantic_contact` (bool), `requires_mutual_willingness` (bool), `privacy_level` (`public|private_handoff`), `canonical_hash`, `semantic_cluster_id`. Moods classify questions cross-cuttingly across existing quotas without duplicate inflation.

## 3. Dynamic Variables
Whitelist: `{player_name}`, `{target_name}`, `{partner_name}`, `{friend_name}`, `{sibling_name}`, `{couple_1_player_1}`, `{couple_1_player_2}`, `{couple_2_player_1}`, `{couple_2_player_2}`, `{selected_subgroup}`. All resolved against verified eligible pairs/subgroups and HTML-escaped prior to presentation.
