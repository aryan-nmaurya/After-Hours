# After Hours — Stage 2 Content Production Report (`2,500` Master Templates / `5,000` Localized Entries)

> Historical checkpoint from the previous multilingual workflow. See [current implementation status](IMPLEMENTATION_STATUS.md).

**Date:** 2026-12-20  
**Status:** **COMPLETE — Awaiting user approval before Stage 3 (`5,000`)**  
**Authoring Mode:** Direct native agent intelligence & parallel subagents only (`direct_agent`)  
**External LLM API Calls / Spend:** **`0` calls / `$0.00`** (`GEMINI_STATIC_GENERATION_ENABLED=false`)  
**Active Languages:** English (`en`) & natural urban Hinglish (`hinglish`) only (`hi` archived safely: `474` rows preserved, `0` active)  
**Approval Discipline:** **`0` auto-approved** (`review_status="draft"`, `lifecycle_state="human_review_pending"`, `quality_score=None` on all `2,500` agent templates). Existing `53` curated approved templates remain intact.

---

## 1. Exact Allocation & Milestone Summary

| Content Allocation | Stage 2 Target | DB Committed (`draft`) | Localized (`en` + `hinglish`) | Final Release Target (`25k`) | % of Final Target |
|---|---:|---:|---:|---:|---:|
| `core_20k:normal` | `400` | **`400`** | `800` | `4,000` | `10.0%` |
| `core_20k:teen` | `800` | **`800`** | `1,600` | `8,000` | `10.0%` |
| `core_20k:adult` | `800` | **`800`** | `1,600` | `8,000` | `10.0%` |
| `adult_relationship_5k:adult` | `500` | **`500`** | `1,000` | `5,000` | `10.0%` |
| **Total (Agent-Authored)** | **`2,500`** | **`2,500`** | **`5,000`** | **`25,000`** | **`10.0%`** |

### Wave Breakdown (`content/authored/manifest.json`)
- `benchmark_130`: `130`
- `stage1_500`: `372` (Stage 1 total: `502`)
- `wave_2a` (`w2a_01`–`w2a_07`): `497`
- `wave_2b` (`w2b_01`–`w2b_07`): `499`
- `wave_2c` (`w2c_01`–`w2c_07`): `453`
- `wave_2d` (`w2d_01`–`w2d_08`): `549`
- **Total new in Stage 2:** **`1,998`** → **`2,500` unique master templates / `5,000` localized entries**

---

## 2. Checkpoint Validation Metrics (Sequential DB Imports)

| Checkpoint Report | Files | Rows Processed | First-Pass Valid/Imported | Duplicates | Rejected | Auto-Approved | External API Calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| [checkpoint_1000_validation.json](file:///c:/Users/aryan/Documents/AfterHours/content/authored/reports/checkpoint_1000_validation.json) | 7 | 498 | 482 | 4 | 12 | 0 | 0 |
| [checkpoint_1500_validation.json](file:///c:/Users/aryan/Documents/AfterHours/content/authored/reports/checkpoint_1500_validation.json) | 7 | 501 | 490 | 2 | 9 | 0 | 0 |
| [checkpoint_w2c_partial_validation.json](file:///c:/Users/aryan/Documents/AfterHours/content/authored/reports/checkpoint_w2c_partial_validation.json) | 6 | 376 | 369 | 0 | 7 | 0 | 0 |
| `w2c_06_adult_games.jsonl` (post-429 resume) | 1 | 77 | 77 | 0 | 0 | 0 | 0 |
| [checkpoint_2500_validation.json](file:///c:/Users/aryan/Documents/AfterHours/content/authored/reports/checkpoint_2500_validation.json) | 7 | 549 | 526 | 9 | 14 | 0 | 0 |
| [checkpoint_2500_patch_validation.json](file:///c:/Users/aryan/Documents/AfterHours/content/authored/reports/checkpoint_2500_patch_validation.json) + `w2d_08` | 3 + 1 | 150 + 2 | 22 + 1 | 128 + 1 | 0 | 0 | 0 |

**Notable genuine duplicates held back (not forced in):**
- Wave 2A: `ag_w2a6_024` (lip-kiss near-duplicate).
- Wave 2B: `ag_w2b7_064`, `ag_w2b7_070`.
- Wave 2D: `ag_w2d5_072` (bluff with zero prep near-duplicate) and `ag_w2d7_034` (replaced cleanly with fresh multi-couple card `ag_w2d8_002`).

**Root-cause dedup fix made in Stage 2 (`validators.py`):**
- Shared scoring/timer boilerplate (`Match=1pt`, `Trio=1pt`, `5s each, name 3`, `15s`, `tie pe`, `batayein`) dominated Jaccard/bigram overlap across distinct `COUPLE_VS_COUPLE` prompts (e.g., *fridge-opening excuses* collided with *monsoon snacks*).
- Added `_strip_dedup_boilerplate()` in [validators.py](file:///c:/Users/aryan/Documents/AfterHours/backend/apps/content/validators.py) (TDD test added in [test_stage2_technical_fixes.py](file:///c:/Users/aryan/Documents/AfterHours/backend/tests/test_stage2_technical_fixes.py)) — distinct CVC prompts pass while genuine duplicates (`rainy monsoon snacks` vs `monsoon snacks`) are still rejected.

---

## 3. Complete Coverage Matrix (`2,500` Unique Master Templates)

### By Game (12/12 — Balanced; `truth_or_dare` = `12.0%`)
| Game | Count | % |
|---|---:|---:|
| `truth_or_dare` | `300` | `12.0%` |
| `would_you_rather` | `218` | `8.7%` |
| `most_likely_to` | `214` | `8.6%` |
| `hot_seat` | `211` | `8.4%` |
| `rapid_fire` | `210` | `8.4%` |
| `this_or_that` | `206` | `8.2%` |
| `finish_the_sentence` | `203` | `8.1%` |
| `never_have_i_ever` | `202` | `8.1%` |
| `wrong_answers_only` | `201` | `8.0%` |
| `five_second_rule` | `189` | `7.6%` |
| `two_truths_and_a_lie` | `186` | `7.4%` |
| `friendship_test` | `160` | `6.4%` |

### By Primary Mood (13/13)
| Mood | Count | Mood | Count |
|---|---:|---|---:|
| `funny` | `388` | `reckless` | `183` |
| `savage` | `291` | `mysterious` | `161` |
| `awkward` | `226` | `competitive` | `132` |
| `chaotic` | `219` | `deep` | `130` |
| `spicy` | `202` | `wholesome` | `129` |
| `romantic` | `196` | `nostalgic` | `126` |
| `icebreaker` | `117` | | |

### By Targeting Type (7/7), Intensity (5/5), Coordination Mode & Physical Contact
- **Targeting:** `ALL_PLAYERS: 987`, `PAIR: 682`, `INDIVIDUAL: 551`, `SUBGROUP: 96`, `COUPLE_VS_COUPLE: 79`, `MULTI_PAIR: 79`, `TEAM: 26`.
- **Intensity:** `I1: 258`, `I2: 756`, `I3: 782`, `I4: 542`, `I5: 162`.
- **Coordination Mode:** `engine_tracked: 1,985`, `table_coordinated: 515` (all `two_truths_and_a_lie`, live improv dares, and multi-couple/team scoring prompts normalized consistently).
- **Templates with explicit `timer_hint_seconds`:** `600`.
- **Physical Contact Type:** `none: 2,458`, `forehead_cheek_kiss: 15`, `hug: 14`, `lip_kiss: 12`, `light: 1`.
- **`adult_relationship_5k` Categories (`500` total):** `multi_couple_challenges: 75`, `couple_vs_couple_competitions: 72`, `couple_romantic_questions: 64`, `bold_relationship_questions: 61`, `mixed_group_relationship: 60`, `creative_couple_activities: 54`, `romantic_memories: 48`, `relationship_compatibility: 35`, `romantic_dares_kissing: 31`.

---

## 4. Technical Fixes & Post-Fix Invariant Verification

### Technical Fixes Completed in Stage 2
1. **Template-specific timer parity:** `RapidFireEngine` and `FiveSecondRuleEngine` in [core_games.py](file:///c:/Users/aryan/Documents/AfterHours/backend/apps/games/engines/core_games.py) and [coreGames.ts](file:///c:/Users/aryan/Documents/AfterHours/frontend/features/games/engines/coreGames.ts) now honor `timer_hint_seconds` (`5..180s`).
2. **`coordination_mode` payload honesty:** Exposed in round `public_state` and `_bind_prompt_for_round` in [services.py](file:///c:/Users/aryan/Documents/AfterHours/backend/apps/game_sessions/services.py) and `agent_authoring.py`.
3. **Conceptual dedup upgraded:** Added suffix stemming, content-bigram overlap, EN/Hinglish consent-boilerplate stripping, and CVC scoring-boilerplate stripping in [validators.py](file:///c:/Users/aryan/Documents/AfterHours/backend/apps/content/validators.py), plus `{selected_subgroup}` ↔ `SUBGROUP` guard.

### Full `2,500`-Template Post-Fix Invariant Scan
- `missing_en_or_hi`: **`0`**
- `devanagari_in_hi`: **`0`**
- `placeholder_mismatch`: **`0`** *(caught & fixed `ag_w2b3_014` EN restoration)*
- `mood_game_mismatch`: **`0`**
- `sakte_ho_remaining` (informal consent prefix): **`0`**
- `t2l_not_table_coord`: **`0`**
- `contact_missing_willingness`: **`0`**
- `contact_missing_optout_en` / `contact_missing_optout_hi`: **`0` / `0`**
- `sibling_contact`: **`0`**
- `adult_missing_proh_family`: `2` (verified intentional: `ag_b130_dee_03` and `ag_b130_dee_06` are wholesome, non-romantic deep sibling/friend appreciation questions from `benchmark_130`).
- `auto_approved`: **`0`** | `non_null_quality_score`: **`0`**
- `active_hi`: **`0`** | `archived_hi`: **`474`** (preserved)
- **Automated Regression Suite:** Backend `ruff check .` (`0` errors), `pytest -v` (**`62 passed, 12 warnings in 10.41s`**). Frontend (unchanged since last Stage 2 pass): `typecheck` (`0` errors), Vitest (`6/6`).

---

## 5. Blind Independent Editorial Review Findings & Fixes Applied

A fresh `research` subagent blindly audited **219 entries** (`212` unique Stage 2 keys): **ALL `33` contact/romantic cards**, **`40/152` I5 cards**, **`50/126` `MULTI_PAIR` / `COUPLE_VS_COUPLE` cards**, and **`96` stratified cards** across all 12 games.

- **Unvarnished Editorial Verdict:** **Conditional Pass — ~`7.0 / 10` bar** *(NOT fabricating 9–10/10!)* — hard safety and urban Indian cultural texture are genuinely strong (e.g., *pankhe wali seat*, *one-tip-one-hand*, *jugaadu hostel spoons*, *shaadi-aunty questions*, *store-bought mithai recipe troll*, *1:47 AM `so gaye kya?`*), **but** Stage 3 must tighten trope monoculture and I4/I5 calibration.
- **Concrete Fixes Applied Atomically to Both JSONLs & DB (`db_synced=168`, `s1_hi_prefix_fixed=38`, `s1_t2l_coord_fixed=111`):**
  1. **Universal Hinglish consent register fix:** Replaced `Optional — kabhi bhi skip kar sakte ho, koi pressure nahi:` → `Optional — kabhi bhi skip kar sakte hain, koi pressure nahi:` across ALL Stage 1 & Stage 2 contact cards (`0` remaining).
  2. **22 contact cards strengthened for in-body mutual consent / zero pressure:** Rewrote `ag_w2a6_017/020/021/022/025`, `ag_w2a7_001/002/003/004`, `ag_w2b7_027/028/029/042/043`, `ag_w2c7_036..041`, and `ag_w2d6_017/018` — removed countdown/audience pressure, replaced legalistic `razamandi se`/`jodi-dar`, bumped `ag_w2a7_003` (dual-couple lip kiss) and `ag_w2c7_040/041` + `ag_w2d6_017/018` lip kisses to **`I5`**.
  3. **EN ↔ Hinglish semantic, POV & register fixes:** `ag_w2c7_027` (`___` + `your`/`aapka` + `funny`), `ag_w2a7_019` (synced EN to funnier HI), `ag_w2d5_049`, `ag_w2c5_047`, `ag_w2b3_014` (`ball pen`), `ag_w2b7_061`, `ag_w2c5_026` (replaced LinkedIn hustle prompt), `ag_w2a4_060`, `ag_w2b4_063`, `ag_w2d4_065` (`dwara`), `ag_w2d4_005` (`ke kaaran`), `ag_w2d7_024` (`gupt samjhaute`), `ag_w2a7_013` (`lapakta`), `ag_w2d4_048`, `ag_w2d3_075`, `ag_w2b7_049`, `ag_w2d7_046/049/050` (`tie pe ...`).
  4. **Game-format, spoiler, willingness & intensity fixes:** Stripped EN spoiler in `ag_w2a1_057`; refiled `ag_w2b4_007` → `never_have_i_ever` and `ag_w2a5_038` → `this_or_that`; replaced purple prose `ag_w2a5_029`; downgraded inflated I5 cards `ag_w2c5_001` (`I3`), `ag_w2b4_060` (`I2`), `ag_w2c5_060` (`I3`), `ag_w2a5_029` (`I4`); stripped spurious `requires_mutual_willingness` on `ag_w2b4_060`/`ag_w2c5_001`/`ag_w2c5_016`; normalized `ag_w2b6_053`, `ag_w2c5_016`, `ag_w2a2_023`, `ag_w2c2_013`, `ag_w2d6_020`, and **all `186` `two_truths_and_a_lie`** rows to `table_coordinated`; fixed mid-sentence `", Name 3"` → `", name 3"` in `five_second_rule` EN.

---

## 6. Representative Prompts (Post-Fix)

### Across All 13 Moods
- **`funny`** (`ag_w2a1_053`, `rapid_fire`, normal, I1, `INDIVIDUAL`): EN: *{player_name}, 15 seconds! List as many classroom stationery items as you can without repeating a single word!* | HI: *{player_name}, 15 second! Bina repeat kiye jitne zyada ho sake stationery items ke naam tezi se batayein!*
- **`savage`** (`ag_w2b2_017`, `friendship_test`, teen, I3, `PAIR`): EN: *During club-committee politics, which sneaky move gives away that {target_name} definitely wants the top spot?* | HI: *Club committee politics mein kaunsi chalaki batati hai ki {target_name} ko pakka top position chahiye?*
- **`reckless`** (`ag_w2c5_026`, `never_have_i_ever`, adult, I5, `ALL_PLAYERS`): EN: *Never have I ever texted 'family emergency' from a completely boring gathering only to get spotted twenty minutes later laughing at a midnight street-food stall.* | HI: *Maine kabhi ek boring gathering se 'family emergency' bol kar nikalne ke bees minute baad hi kisi midnight street-food stall pe pakde jaane ka risk nahi liya.*
- **`chaotic`** (`ag_w2b3_036`, `five_second_rule`, teen, I3, `INDIVIDUAL`): EN: *{player_name}, name 3 disasters that reliably strike thirty minutes before the annual fest sound-check starts!* | HI: *{player_name}, 5 second mein 3 aisi gadbadein batayein jo annual fest sound-check se tees minute pehle zaroor ho jaati hain!*
- **`romantic`** (`ag_w2b2_035`, `this_or_that`, teen, I2, `ALL_PLAYERS`): EN: *Making your crush laugh during a dead-quiet lecture vs getting invited to grab extra canteen chai after class?* | HI: *Shaant lecture mein crush ko chupke se hasana vs class ke baad canteen chai ka invite milna?*
- **`spicy`** (`ag_w2a5_033`, `rapid_fire`, adult, I4, `INDIVIDUAL`): EN: *{player_name}, 15 seconds! Drop as many confident, non-cheesy first-move lines as you can — zero clichés allowed!* | HI: *{player_name}, 15 second! Jitne confident, non-cheesy first-move lines aa sakein utne drop karo — bilkul clichés nahi!*
- **`awkward`** (`ag_w2d1_009`, `friendship_test`, normal, I2, `PAIR`): EN: *When {target_name}'s weekend sponge cake refuses to rise and comes out dense and flat, what do they rename it?* | HI: *Jab {target_name} ka weekend sponge cake phoolne ke bajay bilkul chapta ban jaye, toh woh use kya naam dete hain?*
- **`mysterious`** (`ag_w2d2_055`, `two_truths_and_a_lie`, teen, I3, `PAIR`): EN: *Theme: Hidden group-chat names — guess with {target_name} from two real contact tags and one fake code name.* | HI: *Theme: Chhupe hue group-chat naam — {target_name} ke saath do asli contact labels aur ek fake code name batayein.*
- **`competitive`** (`ag_w2a1_023`, `most_likely_to`, normal, I2, `ALL_PLAYERS`): EN: *Who is most likely to claim the exact middle of the family sofa and defend both armrests like a prized trophy?* | HI: *Family sofa ke beech wali jagah par kabza karke dono armrest ko trophy ki tarah bachane mein sabse aage kiski ginti hogi?*
- **`deep`** (`ag_w2a6_055`, `finish_the_sentence`, adult, I4, `PAIR`): EN: *Ten years from tonight, {player_name} hopes {partner_name} still laughs with the exact same spark whenever ___* | HI: *Aaj se das saal baad bhi {player_name} chahte hain ki {partner_name} usi chamak ke saath hasein jab bhi ___*
- **`wholesome`** (`ag_w2b1_004`, `friendship_test`, normal, I1, `PAIR`): EN: *When a playful neighborhood puppy runs up carrying a single stray slipper, how does {target_name} react first?* | HI: *Jab gali ka koi shararti puppy ek chappal munh mein dabaye bhaag kar aaye, toh {target_name} sabse pehle kya karte hain?*
- **`nostalgic`** (`ag_w2d2_060`, `two_truths_and_a_lie`, teen, I2, `ALL_PLAYERS`): EN: *Theme: Rain-delayed lane games — share two true monsoon-match adventures and one totally made-up comeback lie.* | HI: *Theme: Baarish mein ruke gully matches — do asli monsoon-match kisse aur ek fake comeback jhooth batayein.*
- **`icebreaker`** (`ag_w2c6_037`, `rapid_fire`, adult, I3, `INDIVIDUAL`): EN: *{player_name}, 15 seconds! Name cozy zero-effort comforts that instantly rescue your mood after a brutal week!* | HI: *{player_name}, 15 second! Thake hue hafte ke baad mood turant fresh karne wale cozy zero-effort comforts boliye!*

### Across All 12 Games
- **`truth_or_dare`** (`ag_w2a6_015`, wholesome, adult, I3, `PAIR`): *Which quiet strength in {partner_name} do you notice when everyone else misses it, {player_name}?*
- **`never_have_i_ever`** (`ag_w2c1_027`, awkward, normal, I1, `ALL_PLAYERS`): *Never have I ever tapped a giant laughing sticker in the family group before reading the full message above it.*
- **`most_likely_to`** (`ag_w2a1_029`, wholesome, normal, I1, `ALL_PLAYERS`): *Who is most likely to still pull out a ten-year-old family story just to win a harmless dinner-table bet?*
- **`would_you_rather`** (`ag_w2b1_036`, chaotic, normal, I2, `ALL_PLAYERS`): *Would you rather play hide-and-seek wearing squeaky foam sandals or play park badminton using a flat wooden frying spatula?*
- **`this_or_that`** (`ag_w2b2_028`, funny, teen, I2, `ALL_PLAYERS`): *Finding one iconic vintage jacket for 150 rupees vs finding three solid everyday tees in the same budget?*
- **`rapid_fire`** (`ag_w2d3_022`, icebreaker, teen, I2, `INDIVIDUAL`): *{player_name}, 15 seconds! Call out classic poses friends strike to claim the best angle in a group photo!*
- **`five_second_rule`** (`ag_w2a5_053`, savage, adult, I4, `INDIVIDUAL`): *{player_name}, name 3 dramatic slow-motion clichés people secretly attempt to look mysteriously charming!*
- **`hot_seat`** (`ag_w2a4_035`, savage, adult, I4, `INDIVIDUAL`): *{player_name}, what is the pettiest win you celebrated privately after proving someone quietly doubted your chances?*
- **`wrong_answers_only`** (`ag_w2b1_057`, funny, normal, I1, `ALL_PLAYERS`): *Wrong answers only: Where do festival fairy lights really go all year to get tangled into one giant knot?*
- **`finish_the_sentence`** (`ag_w2a2_056`, wholesome, teen, I2, `PAIR`): *The clearest proof that {player_name} would never leave {friend_name} hanging on a chaotic morning is ___*
- **`two_truths_and_a_lie`** (`ag_w2d1_016`, nostalgic, normal, I1, `ALL_PLAYERS`): *Theme: Rainy veranda tea snacks - share two true monsoon snack combos you really ate and one fake pairing.*
- **`friendship_test`** (`ag_w2b1_011`, wholesome, normal, I1, `PAIR`): *Which festive morning task quietly makes {target_name} feel happiest while everyone gets the house ready?*

---

## 7. Unresolved Issues & Stage 3 Guardrails (Do NOT Start Stage 3 Until Approved)

1. **Stage 3 Creative Guardrails (to close the `7.0` → `9.0+` gap):**
   - Strictly cap AI-voice tics (`quietly`/`chupchaap` 14.6% in audit, `secret`/`raaz` 13.2%, `imaginary/pretend` in couple dares).
   - Zero corporate/LinkedIn hustle framing (`spreadsheet meeting`, `side venture`, `passion lead`) classified as `reckless` or `I5`.
   - Enforce true `I4`/`I5` intensity calibration (real tension, sharp humor, bold social risk, genuine adult chemistry — not snack-table or voice-note warmups).
   - Move `COUPLE_VS_COUPLE` matchup headers and `1pt / tie` scoring tags into structured UI metadata rather than repeating 4 full names inline inside every prompt string.
   - Always include `"5s"`/`"5 seconds"` in `five_second_rule` EN prompts (matching HI `"5 second mein"`).
   - Keep `skip kar sakte hain` + in-body mutual-consent phrasing mandatory on all contact cards; reserve `requires_mutual_willingness=true` for actual contact/vulnerable dares.
2. **Human Playtesting & Approval:** All `2,500` agent-authored drafts await human review / table playtesting before promoting to `approved` (`0` auto-approved).
3. **Production Infrastructure Blocker (unchanged):** Docker Desktop / PostgreSQL 16 + Redis 7 Linux Engine unavailable on this headless Windows host; live `EXPLAIN (ANALYZE, BUFFERS)` and `4 GB / 8 GB` container load benchmarks remain blocked until executed on a Docker host.
4. **Stage 3 Hold:** **Stage 3 (`5,000` master templates) has NOT been started.** Awaiting explicit user review and go-ahead.
