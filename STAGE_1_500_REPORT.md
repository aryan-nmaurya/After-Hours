# After Hours — Stage 1 Production Report (`502` Master Templates / `1,004` Localizations)

> Historical checkpoint from the previous multilingual workflow. See [current implementation status](IMPLEMENTATION_STATUS.md).

**Milestone:** Stage 1 (`500` target → **`502` delivered**: `130` benchmark + `372` new across 6 parallel native subagent shards)  
**External LLM API Spend:** **`$0.00` (0 external calls)**  
**Approval Status:** **`0` auto-approved** · **`502 / 502`** in `review_status="draft"`, `lifecycle_state="human_review_pending"`, `quality_score=None`  
**Manifest:** [manifest.json](file:///c:/Users/aryan/Documents/AfterHours/content/authored/manifest.json) | **Raw Initial Report:** [stage1_500_validation.json](file:///c:/Users/aryan/Documents/AfterHours/content/authored/reports/stage1_500_validation.json)

---

## 1. Final Benchmark Fixes & Game Engine Compatibility Audit

### All 8 Benchmark Corrections Applied (`130 / 130` re-validated)

- `ag_b130_com_06`: Aligned EN & Hinglish rating subject (`stubbornness`, self-rate vs partner-guess).
- `ag_b130_com_01`: Disambiguated simultaneous answer (`Subject` chosen per couple first; tie repeats on other partner).
- `ag_b130_mys_04`: Added explicit 5s secret truth-teller assignment (`tap one truth-teller; everyone else bluffs`).
- `ag_b130_cha_03`: Scoped banned-word mechanic to **this round only** (no unimplemented cross-round engine state).
- `ag_b130_rec_09` & `ag_b130_spi_06`: Removed pressure wording (`no backing out`, `no dodging`).
- `ag_b130_rom_09`: Reframed warm hug as celebratory & voluntary (removed `owes`).
- `ag_b130_spi_04`: Restored full payoff clause in Hinglish matching EN.

### Game Engine Verification (`backend/apps/games/engines/core_games.py`)

- **Natively supported by engines:** `truth_or_dare` (`choose_kind`, `complete`, `skip`), `never_have_i_ever` (private `have`/`never`/`pass` + aggregate tally), `most_likely_to` (nomination tally), `would_you_rather` (private A/B `%`), `this_or_that` (binary pick), `rapid_fire` (countdown timer + answer/pass counter; default `30s`).
- **Table-narrated (not engine-tracked):** Cross-round rule modifiers (`cha_03` fixed to single-round!), multi-couple point scoreboards (`COUPLE_VS_COUPLE` / `MULTI_PAIR`), and secret subgroup assignments (`mys_04` finger-tap). Per-card `timer_hint_seconds` is stored on templates and ready for UI display; `RapidFireEngine` currently reads session `rapid_fire_seconds` (default `30s`).

---

## 2. Stage 1 Coverage Matrix (`502` Master Templates / `1,004` Active `en` + `hinglish`)

| Dimension | Distribution |
|---|---|
| **Allocations** | `core_20k:normal`: **125** / 4,000 · `core_20k:teen`: **153** / 8,000 · `core_20k:adult`: **134** / 8,000 · `adult_relationship_5k`: **90** / 5,000 |
| **Games (all 12 — ToD = 12.0%)** | `finish_the_sentence`: **42**, `five_second_rule`: **42**, `friendship_test`: **40**, `hot_seat`: **42**, `most_likely_to`: **42**, `never_have_i_ever`: **42**, `rapid_fire`: **42**, `this_or_that`: **34**, `truth_or_dare`: **60**, `two_truths_and_a_lie`: **40**, `would_you_rather`: **36**, `wrong_answers_only`: **40** |
| **Moods (all 13)** | `awkward`: **57**, `chaotic`: **51**, `competitive`: **31**, `deep`: **27**, `funny`: **78**, `icebreaker`: **27**, `mysterious`: **25**, `nostalgic`: **28**, `reckless`: **29**, `romantic`: **34**, `savage`: **49**, `spicy`: **38**, `wholesome`: **28** |
| **Targeting (all 7 — 40.6% rel-bound)** | `ALL_PLAYERS`: **194**, `COUPLE_VS_COUPLE`: **18**, `INDIVIDUAL`: **103**, `MULTI_PAIR`: **14**, `PAIR`: **149**, `SUBGROUP`: **17**, `TEAM`: **7** |
| **Intensity (all 5)** | `I1`: **78**, `I2`: **141**, `I3`: **170**, `I4`: **103**, `I5`: **10** |

---

## 3. Deterministic Validation & Initial Rejection Reasons

- **First-pass sequential import (`372` new Stage 1 rows):** **`356 / 372` (`95.7%`) passed**, **`0` duplicates**, **`16` rejected** (all harmless schema/keyword catches — zero unsafe prompts!):
  - `6×` schema enum (`privacy_level="semi_private"` on `ag_s1c_016, 021, 023, 052, 056, 062`) → fixed to `private_handoff`/`public`.
  - `2×` placeholder/targeting mismatch (`ag_s1d_031, 064`) → fixed to `COUPLE_VS_COUPLE` (`min_eligible_pairs: 2, group_size_min: 4`).
  - `1×` game-mood mismatch (`ag_s1f_049` `competitive` on `truth_or_dare`) → fixed to `chaotic` primary + `competitive` tag.
  - `7×` conservative safety-regex collisions (`shot` in `opening shot`, `balcony`, `date` in Hinglish `normal`, `burn` in `slow-burn`, `traffic`, `crush` in `teen` `allowed=['any']`) → reworded cleanly without weakening safety guards.
- **Re-import:** **`16 / 16` passed** → **`502 / 502` total valid, `0` duplicates, `0` rejected.**

---

## 4. Independent Editorial Review Findings & 28 Fixes Applied

A blind `research` subagent audited representative slices across ALL 6 shards **plus all 32 special cards** (physical contact, `MULTI_PAIR`, `COUPLE_VS_COUPLE`, `I5`).

- **Confirmed strengths:** Zero family/sibling romantic leakage, zero partner swapping, zero coercive/alcohol dares, standout Desi house-party voice in S1-E (`pressure cooker`, `biscuit tin sewing kit`, `front-door 40-min goodbye`) and sharp emotional observations in S1-D.
- **28 targeted fixes applied & re-validated cleanly (`28 / 28` committed, `0` dupes):**
  - Runtime bug fixed: `ag_s1d_066` (`{selected_subgroup}` → `SUBGROUP`).
  - Meaning/consent fixes: `ag_s1f_048` (`unki` → `apni`), `ag_s1f_045` & `ag_s1f_050` (restored explicit `koi pressure nahi` / `agar dono ka mann ho` in HI), `ag_s1c_017` & `ag_s1c_053` (removed `any` from `romantic_flirting` PAIR cards).
  - Category/mechanic/intensity fixes: `ag_s1a_032` (`couple_romantic_questions`), `ag_s1c_056` (fast 5SR replacement), `ag_s1c_060` (tightened to `<=28w` `COUPLE_VS_COUPLE`), `ag_s1d_055` & `ag_s1d_064` (clean FTS stems), `ag_s1a_023` (`I4`) & `ag_s1a_053` (`I3`).
  - Duplicate & Hinglish polish: replaced `ag_s1b_066` (3rd furniture assembly), `ag_s1e_003` (fridge dupe), `ag_s1f_006` (wave-behind), `ag_s1f_025` (leaving-in-5-mins); fixed `ag_s1a_019, 022, 026, 033, 036, 054`, `ag_s1b_055, 063`, `ag_s1c_022`, `ag_s1d_027`, `ag_s1f_043`.
- **Guardrails Locked for Stage 2 (`2,500`):** Enforce `<= 30w` cap on `rapid_fire`/`five_second_rule`, cross-shard trope caps (`1–4 AM`/nocturnal, movie/trailer, restaurant/bill, flat-pack furniture), single Hinglish `aap`/neutral register guide, varied MLT endings (ban repeating `ke sabse zyada chances kiske hain?` on every card), and `{selected_subgroup}` ↔ `SUBGROUP` check in `validators.py`.

---

## 5. Representative Sample Across All 6 Stage 1 Shards

- `ag_s1a_009` · `never_have_i_ever` · `teen` · `reckless` · `ALL_PLAYERS` · I3  
  - **EN:** Never have I ever claimed I had the whole syllabus covered with dead-serious confidence five minutes before an exam I never even opened.  
  - **Hinglish:** Maine kabhi bina ek page khole exam se paanch minute pehle full confidence se yeh nahi kaha ki poora syllabus covered hai.
- `ag_s1a_018` · `never_have_i_ever` · `adult` · `awkward` · `ALL_PLAYERS` · I3  
  - **EN:** Never have I ever stayed an extra painful hour on a dead coffee date strictly because I already paid for the overpriced dessert.  
  - **Hinglish:** Maine kabhi kisi boring coffee date par ek extra ghanta sirf isliye nahi kaata kyunki mehenge dessert ka bill pehle hi paid tha.
- `ag_s1a_030` · `never_have_i_ever` · `adult` · `spicy` · `PAIR` · I5  
  - **EN:** Never have I ever fantasized about sneaking away with {partner_name} during a boring family function and locking the bedroom door for twenty minutes.  
  - **Hinglish:** Maine kabhi kisi boring family function ke beech {partner_name} ke saath chupke se nikal kar bees minute ke liye kamra band karne ke baare mein nahi socha.
- `ag_s1a_049` · `most_likely_to` · `adult` · `savage` · `ALL_PLAYERS` · I4  
  - **EN:** Who is most likely to lecture everyone about "protecting my peace" all week and still unblock the exact same red flag by Saturday midnight?  
  - **Hinglish:** Poora hafta "peace chahiye" ka lecture dene ke baad Saturday raat ko wahi purane red flag ko unblock karne ke sabse zyada chances kiske hain?
- `ag_s1b_026` · `would_you_rather` · `adult` · `spicy` · `ALL_PLAYERS` · I4  
  - **EN:** Would you rather fall hard for wild magnetic chaos with terrible timing or stay with someone effortlessly steady who never keeps you guessing even once?  
  - **Hinglish:** Imandaari se bolo — wild magnetic chemistry jiski timing hamesha kharab ho, ya bilkul calm steady pyaar jisme koi unpredictable twist na ho?
- `ag_s1b_055` · `this_or_that` · `adult` · `chaotic` · `ALL_PLAYERS` · I4  
  - **EN:** Blunt honesty that stings for five minutes vs polite silence that lingers for five months?  
  - **Hinglish:** Aisi seedhi baat jo 5 minute kadwi lage vs polite chuppi jo 5 mahine tak andar se chubhe?
- `ag_s1b_059` · `this_or_that` · `adult` · `spicy` · `ALL_PLAYERS` · I4  
  - **EN:** Late-night voice note in a sleepy voice vs cheeky handwritten note slipped quietly into your pocket?  
  - **Hinglish:** Late-night neend bhari awaaz mein voice note vs chupke se pocket mein rakha cheeky handwritten note?
- `ag_s1c_014` · `rapid_fire` · `teen` · `icebreaker` · `INDIVIDUAL` · I2  
  - **EN:** {player_name}, 20-second verdict sprint! Give instant yes-or-no takes plus a 3-word reason on: pineapple on pizza, voice notes over 2 minutes, replying only 'k', and clapping when a plane lands.  
  - **Hinglish:** {player_name}, 20 second ka verdict sprint! Haan ya naa plus 3-word reason do: pizza pe pineapple, 2 minute se lambe voice notes, sirf 'k' reply karna, aur plane land hone pe taliyan bajana.
- `ag_s1c_018` · `rapid_fire` · `adult` · `chaotic` · `INDIVIDUAL` · I3  
  - **EN:** {player_name}, summarize your wildest first-date plot twist in 15 seconds — booming movie-trailer voice required, ending with 'Coming soon to regret near you!'  
  - **Hinglish:** {player_name}, apne sabse wild first-date plot twist ko 15 second mein sunao — full movie-trailer awaaz mein, aur end mein bolo 'Jaldi aa raha hai pachtava near you!'
- `ag_s1c_060` · `five_second_rule` · `adult` · `competitive` · `COUPLE_VS_COUPLE` · I4  
  - **EN:** 5s showdown: {couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2} — name 3 habits that spark silly debates in your house!  
  - **Hinglish:** 5s showdown: {couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2} — 3 aisi aadatein bolo jinpe ghar mein silly behas chhid jaati hai!
- `ag_s1d_002` · `hot_seat` · `normal` · `funny` · `PAIR` · I2  
  - **EN:** {player_name}, what's one childhood rule you broke that {sibling_name} got blamed for, and you've never properly confessed until right now?  
  - **Hinglish:** {player_name}, bachpan ka kaunsa rule aapne toda tha jiska ilzaam {sibling_name} pe lag gaya, aur aaj tak sahi se admit nahi kiya?
- `ag_s1d_028` · `hot_seat` · `adult` · `spicy` · `PAIR` · I4  
  - **EN:** {player_name}, what's one subtle thing {partner_name} wears, says, or does that instantly flips your mood from "tired" to "cancel the plans, we're staying in"?  
  - **Hinglish:** {player_name}, {partner_name} ki kaunsi ek chhoti si baat, look, ya aadat turant mood ko "thakaan" se "plans cancel, ghar pe hi rehna hai" pe palat deti hai?
- `ag_s1d_059` · `finish_the_sentence` · `adult` · `awkward` · `PAIR` · I3  
  - **EN:** {player_name} and {target_name} share one unspoken mutual agreement never to bring up the night when ___  
  - **Hinglish:** {player_name} aur {target_name} ke beech ek unwritten rule hai ki us raat ka zikr kabhi nahi hoga jab ___
- `ag_s1d_063` · `finish_the_sentence` · `adult` · `wholesome` · `PAIR` · I3  
  - **EN:** If {player_name} and {partner_name} wrote a brutally honest owner's manual for dating each other, chapter one would be titled ___  
  - **Hinglish:** Agar {player_name} aur {partner_name} ek-doosre ko date karne ka honest manual likhein, toh chapter one ka title hoga ___
- `ag_s1e_002` · `wrong_answers_only` · `normal` · `chaotic` · `ALL_PLAYERS` · I2  
  - **EN:** Wrong answers only: What secret meeting happens inside a pressure cooker right before the third whistle goes off?  
  - **Hinglish:** Wrong answers only: Teesri seeti bajne se theek pehle pressure cooker ke andar kaunsi secret meeting chal rahi hoti hai?
- `ag_s1e_004` · `wrong_answers_only` · `normal` · `funny` · `ALL_PLAYERS` · I1  
  - **EN:** Wrong answers only: Why do guests announce "we must leave now" and then spend forty minutes talking near the front door?  
  - **Hinglish:** Wrong answers only: Guests "bas ab nikal rahe hain" bolkar darwaze ke paas chalis minute aur kyun baatein karte hain?
- `ag_s1e_005` · `wrong_answers_only` · `normal` · `awkward` · `ALL_PLAYERS` · I2  
  - **EN:** Wrong answers only: Besides needles and thread, what classified treasure is really hidden inside that royal blue biscuit tin in the cupboard?  
  - **Hinglish:** Wrong answers only: Sui-dhage ke alawa almari wale neele biscuit dabbe ke andar asliyat mein kaunsa khazana chhupa hota hai?
- `ag_s1e_032` · `wrong_answers_only` · `adult` · `reckless` · `ALL_PLAYERS` · I4  
  - **EN:** Wrong answers only: What panic-inducing message popped up that made someone mute their dating app right in the middle of Sunday family lunch?  
  - **Hinglish:** Wrong answers only: Sunday family lunch ke bilkul beech aisa kaunsa message aaya ki kisi ko turant apni dating app mute karni padi?
- `ag_s1f_045` · `truth_or_dare` · `adult` · `romantic` · `PAIR` · I3 · contact=`forehead_cheek_kiss`  
  - **EN:** Optional — skip anytime, zero penalty: {player_name} traces a slow heart on the back of {partner_name}'s hand, shares one reason they still choose them, and offers a soft cheek kiss.  
  - **Hinglish:** Optional — agar dono ka mann ho, koi pressure nahi (kabhi bhi skip kar sakte ho): {player_name} {partner_name} ko ek pyaara compliment dekar soft cheek kiss offer karein.
- `ag_s1f_049` · `truth_or_dare` · `adult` · `chaotic` · `COUPLE_VS_COUPLE` · I3  
  - **EN:** Couple vs Couple showdown! {couple_1_player_1} & {couple_1_player_2} take on {couple_2_player_1} & {couple_2_player_2}: zero words allowed, 25 seconds to mirror your partner's signature dance move. Loudest room cheer wins!  
  - **Hinglish:** Couple vs Couple muqabla! {couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2}: bina bole 25 sec mein apne partner ka signature dance step copy karo. Sabse tez taaliyan jiski team ko milein, woh jeeta!
- `ag_s1f_050` · `truth_or_dare` · `adult` · `romantic` · `COUPLE_VS_COUPLE` · I3 · contact=`forehead_cheek_kiss`  
  - **EN:** Optional — skip anytime, zero penalty: {couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2} — deliver a 10-second romantic movie line to your own partner without blinking. Winning couple can celebrate with a sweet forehead kiss if both want!  
  - **Hinglish:** Optional — koi pressure nahi (kabhi bhi skip kar sakte ho): count of 3 pe {couple_1_player_1} & {couple_1_player_2} aur {couple_2_player_1} & {couple_2_player_2} agar dono chahein toh apne-apne partner ke saath slow lip kiss share karein.
- `ag_s1f_053` · `truth_or_dare` · `adult` · `funny` · `ALL_PLAYERS` · I3  
  - **EN:** Mixed-room director dare! Pick one willing pair in the room and direct their 15-second slow-motion Bollywood entrance — zero contact required, pure cinematic hair-flip energy and dramatic commentary!  
  - **Hinglish:** Mixed-room director dare! Room mein kisi ek willing pair ko 15 second ki slow-motion Bollywood entry direct karo — koi touch nahi, bas pure dramatic hair-flip aur filmy commentary!
