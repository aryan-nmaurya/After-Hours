# After Hours — Refined Direct Agent Benchmark v2.1 (130 Master Templates / 260 Localizations)

> Historical checkpoint from the previous multilingual workflow. See [current implementation status](IMPLEMENTATION_STATUS.md).

**Generation Mode:** `direct_agent` (**`$0.00` external API spend**, `0` LLM calls)  
**Active Locales:** English (`en`) & natural Hinglish (`hinglish`)  
**Validation:** **`130 / 130` deterministic pass · `0` duplicates** (vs curated + Pilot V1 + Pilot V2) · **`0` rejected** · **`0` auto-approved** (`review_status="draft"`, `lifecycle_state="human_review_pending"`, `quality_score=None`)  
**Manifest:** [manifest.json](file:///c:/Users/aryan/Documents/AfterHours/content/authored/manifest.json) | **Bulk Orchestration Plan:** [BULK_AUTHORING_ORCHESTRATION.md](file:///c:/Users/aryan/Documents/AfterHours/docs/BULK_AUTHORING_ORCHESTRATION.md)

---

## 1. Progression Snapshot (No Fabricated Scores)

| Metric | Gemini Pilot V2 (`en`+`hinglish`) | Direct Agent `v1.1` | Direct Agent `v2.1` (Current) |
|---|---:|---:|---:|
| External API Cost | `$0.213913` | `$0.00` | **`$0.00`** |
| Game-Format Failures | `11 / 301` | `0 / 130` | **`0 / 130`** |
| Relationship-Bound (`PAIR`/`SUBGROUP`/`TEAM`/`MULTI_PAIR`/`CVC`) | — | `34 / 130` (26%) | **`62 / 130` (47.7%)** |
| `I4` / `I5` Adult Intensity Coverage | — | `11` I4 / `4` I5 | **`30` I4 / `6` I5** *(adult only; 0 forced into normal/wholesome/icebreaker)* |
| `timer_hint_seconds` Populated | — | `1 / 130` | **`47 / 130`** (aligned across EN/HI) |
| `Competitive` w/ Rules + Timer + Scoring + Tiebreak | — | Partial | **`10 / 10` (100%)** |
| Phone/WhatsApp/Delivery/Swiggy/Zomato/Trip/Harmless Props | Heavy | Present | **`0`** |
| Explicit Opt-Out on Contact/Whisper Cards | Partial | Partial | **`100%` (EN & Hinglish)** |
| Auto-Approved / Fabricated Scores | `0` / AI critic `7.98` | `0` / `None` | **`0` / `None`** |

---

## 2. Coverage Summary (`content/authored/manifest.json`)

- **Valid non-rejected in DB:** `130` | **Human-approved:** `0` | **Remaining to 25K approved:** `25000`
- **By Allocation:** {"adult_relationship_5k:adult": 24, "core_20k:adult": 41, "core_20k:normal": 35, "core_20k:teen": 30}
- **By Mood (10 each):** {"awkward": 10, "chaotic": 10, "competitive": 10, "deep": 10, "funny": 10, "icebreaker": 10, "mysterious": 10, "nostalgic": 10, "reckless": 10, "romantic": 10, "savage": 10, "spicy": 10, "wholesome": 10}
- **By Game (all 12):** {"finish_the_sentence": 9, "five_second_rule": 8, "friendship_test": 5, "hot_seat": 9, "most_likely_to": 16, "never_have_i_ever": 9, "rapid_fire": 14, "this_or_that": 2, "truth_or_dare": 45, "two_truths_and_a_lie": 7, "would_you_rather": 2, "wrong_answers_only": 4}
- **By Targeting (all 7):** {"ALL_PLAYERS": 46, "COUPLE_VS_COUPLE": 5, "INDIVIDUAL": 22, "MULTI_PAIR": 4, "PAIR": 44, "SUBGROUP": 6, "TEAM": 3}
- **By Intensity (all 5):** {"1": 22, "2": 35, "3": 37, "4": 30, "5": 6}

---

## 3. Blind Independent Editorial Critic v2 Audit & Fixes Applied

A fresh, blind `research` subagent reviewed `v2.0` **before** the final polish below and gave an honest **conditional NO-GO (`6.9/10` ruthless midnight-friend read)** citing 12 concrete items + systemic hygiene gaps. All 5 keepers (`fun_01`, `sav_01`, `cha_07`, `cha_08`, `dee_04`) passed untouched.

### Fixes Applied (`v2.0 → v2.1`)

1. **`ag_b130_awk_10`:** Fixed Hinglish typo `"roll play"` → `"confused dusre insaan ka role play karenge!"`.
2. **`ag_b130_cha_01` & `ag_b130_cha_05`:** Fixed Hinglish grammar `"taali jeeti"` → `"jiske liye sabse tez taali baje, woh team jeetegi!"` / `"jise sabse zyada taali mile, woh jeete!"`.
3. **`ag_b130_mys_01`:** Fixed Hinglish `"Explain mana hai!"` → `"Explain karna mana hai!"`.
4. **`ag_b130_rec_06` (ear whisper):** Added `requires_mutual_willingness: true`, `prohibited_relationships`, and explicit optional/note/skip wording in both EN & Hinglish.
5. **`ag_b130_rom_02` & `ag_b130_rom_09`:** Added explicit `"skip anytime, zero penalty"` / `"kabhi bhi skip kar sakte ho"` in both locales + `timer_hint_seconds: 10` on `rom_09` + gender-neutral `"warm hug milega"`.
6. **`ag_b130_com_02`:** Aligned EN tiebreak with HI's funnier version (`"3 excuses you use in peak heat!"`).
7. **`ag_b130_com_05`:** Replaced generic 20s no-blink contest with **20s poker-face exaggerated-compliment roast duel** (relationship-rooted, zero eye-strain!).
8. **`ag_b130_com_06`:** Fixed compatibility scoring math (**self-rating vs partner-guess**) + restored truncated HI tiebreak (`"anniversary/first-meet month bole woh jeetega!"`).
9. **`ag_b130_cha_03`:** Added `15 sec` to HI, hidden written word mechanic, and 1-round `movie-trailer voice` consequence.
10. **`ag_b130_spi_02` & `ag_b130_spi_03`:** Heated `spi_02` HI (`"after-party fantasy plan"`, removed `"secretly"`), smoothed `spi_03` EN out of legal-waiver tone while preserving explicit `OWN partner` + `skip anytime!`.
11. **`ag_b130_mys_06`:** Restored `group` hook in HI, bumped yes/no budget `1 → 3`, aligned `20s`, and excluded `partners`/`spouses` to prevent couples-night crush blowups.
12. **Systemic hygiene sweep:** Patched **`28` adult cards** with explicit `prohibited_relationships`, excluded `siblings` on `fun_08` (`"secret ex"`), fixed `rec_01`/`rec_02` intensity calibration (`I3`/`I4`), fixed `spi_05` HI (`"aag lagata"` → `"spark hai"`), `awk_04` HI (`"aatma nahi jalayi"` → `"beizzati nahi karwayi"`), `fun_02` slash, `fun_10`/`rec_04`/`ice_01`/`mys_03`/`nos_08` gendered Hinglish verbs, and aligned `timer_hint_seconds` across `fun_03`, `rec_04`, `rec_09`, `rom_09`, `who_03`, `mys_02`, `mys_08`.

### Open Editorial Notes for Human Review / Playtest

- Batch-level crutch caps (`exact`, `tiny`, `full`, `kaand`) and `wala`/`waala` spelling normalization are locked into [BULK_AUTHORING_ORCHESTRATION.md](file:///c:/Users/aryan/Documents/AfterHours/docs/BULK_AUTHORING_ORCHESTRATION.md) before launching 25K authoring.
- **No re-score fabricated:** `v2.1` has not been assigned an artificial `9–10/10` score. Human review & live group playtesting remain required to certify real-world entertainment.

---

## 4. Complete 130-Template Refined Catalog (`en` + `hinglish`, v2.1)

### Funny (`01_funny.jsonl`)

**1.** `ag_b130_fun_01` · `core_20k` · `normal` · `truth_or_dare` (`dare`) · `INDIVIDUAL` · I2 · `20s`  
- **EN:** Give a dead-serious 20-second weather forecast predicting the mood swings inside this room tonight.  
- **Hinglish:** 20 second ka newsroom style weather report do — aaj iss room mein kiska mood kab phatega?

**2.** `ag_b130_fun_02` · `core_20k` · `normal` · `wrong_answers_only` (`wrong_answer`) · `PAIR` · I2  
- **EN:** Wrong answers only: How did {player_name} and {target_name} actually become close — skip the boring real story.  
- **Hinglish:** Wrong answers only: {player_name} aur {target_name} ki bonding actually kaise shuru hui? Asli story chhod do!

**3.** `ag_b130_fun_03` · `core_20k` · `teen` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I2 · `10s`  
- **EN:** Who is most likely to rehearse a dramatic exit speech, walk out fiercely, and have to come back ten seconds later because they left their keys?  
- **Hinglish:** Full attitude mein walkout maarke 10 second baad chabi lene wapas aane ka kaand kaun karega?

**4.** `ag_b130_fun_04` · `core_20k` · `normal` · `truth_or_dare` (`dare`) · `SUBGROUP` · I2 · `20s`  
- **EN:** {selected_subgroup} have 20 seconds to act out how this exact group decides where to sit — zero words, pure silent chaos.  
- **Hinglish:** {selected_subgroup} ke paas 20 sec hain — bina bole acting karke dikhao ki yeh group jagah kaise chunta hai!

**5.** `ag_b130_fun_05` · `core_20k` · `teen` · `five_second_rule` (`five_second`) · `PAIR` · I2 · `5s`  
- **EN:** Name 3 phrases {target_name} says right before making a hilariously questionable decision.  
- **Hinglish:** 3 aisi lines bolo jo {target_name} koi ulta decision lene se just pehle pakka bolte hain!

**6.** `ag_b130_fun_06` · `core_20k` · `teen` · `finish_the_sentence` (`sentence`) · `PAIR` · I2  
- **EN:** If {target_name} walked onto a reality show tonight, they'd get famous within one episode purely for...  
- **Hinglish:** Agar {target_name} aaj kisi reality show mein jaayein, toh pehle episode mein hi viral ho jaayenge kyunki...

**7.** `ag_b130_fun_07` · `core_20k` · `teen` · `never_have_i_ever` (`statement`) · `ALL_PLAYERS` · I2  
- **EN:** Never have I ever laughed along hard at a joke while having zero clue what the punchline was.  
- **Hinglish:** Maine kabhi joke bilkul samajh na aane pe bhi sabse zor se fake hansi nahi maari.

**8.** `ag_b130_fun_08` · `core_20k` · `adult` · `rapid_fire` (`rapid`) · `PAIR` · I3 · `15s` · `funny_adult`  
- **EN:** Fast: cast {target_name} in a chaotic wedding — dramatic runaway lead, loud uncle, suspicious cousin, or secret ex?  
- **Hinglish:** Jaldi cast karo! Kisi shaadi mein {target_name} ka role kya hoga — dramatic lead, loud uncle, shakki cousin, ya secret ex?

**9.** `ag_b130_fun_09` · `core_20k` · `normal` · `truth_or_dare` (`dare`) · `PAIR` · I2 · `15s`  
- **EN:** Swap vibes for 15 seconds: {player_name} does their deadpan impression of {target_name} trying to stay calm during an argument.  
- **Hinglish:** 15 sec mimicry: {player_name} dikhaye ki behas mein {target_name} 'calm rehne' ki acting kaise karte hain!

**10.** `ag_b130_fun_10` · `core_20k` · `normal` · `friendship_test` (`preference`) · `PAIR` · I2  
- **EN:** When {target_name} promises 'I'm listening carefully', what are they actually doing?  
- **Hinglish:** Jab {target_name} bolte hain 'haan sun rahe hain, bol', asal mein kya chal raha hota hai?
- **Options EN:** Rehearsing their own reply | Mentally replaying last week | Judging someone's tone | Actually 100% listening  
- **Options Hinglish:** Apna comeback soch rahe hain | Pichhle hafte mein khoye hain | Kisi ki tone judge kar rahe | Sach mein poora sun rahe

### Reckless (`02_reckless.jsonl`)

**1.** `ag_b130_rec_01` · `core_20k` · `adult` · `truth_or_dare` (`dare`) · `ALL_PLAYERS` · I3 · `bold_personal`  
- **EN:** Point directly at the two players here who would last the shortest time sharing a flat — defend your call in one blunt sentence.  
- **Hinglish:** Seedha un do logon ki taraf ishara karo jo ek flat mein saath sabse kam tikenge — ek blunt line mein wajah batao, koi diplomatic answer nahi!

**2.** `ag_b130_rec_02` · `core_20k` · `adult` · `truth_or_dare` (`dare`) · `PAIR` · I4 · `bold_personal`  
- **EN:** Look {target_name} in the eye and confess the opinion you changed about them — from your blunt first impression to who they are now.  
- **Hinglish:** {target_name} ki aankhon mein dekh ke sach bolo — pehli mulaqat ka brutal first impression kya tha, aur aaj kya lagta hai? Ghumana mana hai!

**3.** `ag_b130_rec_03` · `core_20k` · `adult` · `hot_seat` (`hot_seat`) · `INDIVIDUAL` · I4 · `bold_personal`  
- **EN:** Which question do you genuinely pray nobody inside this exact room ever asks you tonight?  
- **Hinglish:** Aaj iss room mein baithe logon se kaunsa ek sawaal hai jo tum dil se dua karte ho ki koi na poochh le?

**4.** `ag_b130_rec_04` · `core_20k` · `adult` · `truth_or_dare` (`dare`) · `ALL_PLAYERS` · I4 · `10s` · `bold_personal`  
- **EN:** Name the one person in this circle who is clearly holding back an opinion tonight — and dare them to say it in ten seconds.  
- **Hinglish:** Aaj kaun apni asli baat daba ke baithe hain? Naam lo — aur unhe 10 sec mein sach bolne ka dare do!

**5.** `ag_b130_rec_05` · `core_20k` · `adult` · `never_have_i_ever` (`statement`) · `ALL_PLAYERS` · I4 · `bold_personal`  
- **EN:** Never have I ever stirred up tiny drama in a group just to see whose side everyone would pick.  
- **Hinglish:** Maine kabhi sirf dekhne ke liye ki sab kiski side lenge, jaan-bujh ke chhota sa kalesh nahi karwaya.

**6.** `ag_b130_rec_06` · `core_20k` · `adult` · `truth_or_dare` (`dare`) · `PAIR` · I5 · `bold_personal` · voluntary  
- **EN:** Optional whisper (or skip/pass a note): share one blunt truth with {target_name} nobody else hears. The room guesses solely from {target_name}'s face — savage, sweet, or shocking!  
- **Hinglish:** Optional — agar dono comfortable hon (ya note pass karo/skip karo): {target_name} ke kaan mein ek blunt sach bolo. Baaki sab sirf unke face se guess karenge — roast, pyaar, ya jhatka!

**7.** `ag_b130_rec_07` · `core_20k` · `teen` · `five_second_rule` (`five_second`) · `INDIVIDUAL` · I3 · `5s`  
- **EN:** Name 3 unhinged things you'd announce on a wedding mic if all shame disappeared for ten seconds.  
- **Hinglish:** 3 aisi wild baatein batao jo sharm khatam hote hi shaadi ke mic pe announce kar doge!

**8.** `ag_b130_rec_08` · `core_20k` · `adult` · `rapid_fire` (`rapid`) · `INDIVIDUAL` · I4 · `10s` · `bold_personal`  
- **EN:** 10 seconds: admit the boldest excuse you pulled to duck out of a plan — and point to who here would still buy it.  
- **Hinglish:** 10 second: kisi plan se bhaagne ka sabse dheet bahana batao — aur ishara karo kaun aaj bhi maan jaayega!

**9.** `ag_b130_rec_09` · `core_20k` · `adult` · `truth_or_dare` (`truth`) · `ALL_PLAYERS` · I4 · `10s` · `bold_personal`  
- **EN:** If someone in this room suddenly left their diary wide open for ten seconds, whose page would tempt you the most? One name — no backing out.  
- **Hinglish:** Agar aaj is room mein kisi ki diary khuli mil jaaye 10 sec ke liye, kiski padhne ka sabse zyada mann karega? Ek naam lo — paltana mana hai!

**10.** `ag_b130_rec_10` · `core_20k` · `adult` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I4 · `bold_personal`  
- **EN:** Who is most likely to boldly crash a total stranger's after-party, stay for two hours, and leave with three new friends?  
- **Hinglish:** Kisi anjaan ki party mein bina invite ghus ke 2 ghante chill maarke naye dost banane ki himmat kiski hai?

### Savage (`03_savage.jsonl`)

**1.** `ag_b130_sav_01` · `core_20k` · `teen` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I3  
- **EN:** Who gives TED-Talk-level life advice while visibly holding their own schedule together with duct tape and hope?  
- **Hinglish:** Khud ki life dua aur jugaad pe chalti hai, par sabko TED Talk waala gyaan kaun deta hai?

**2.** `ag_b130_sav_02` · `core_20k` · `adult` · `hot_seat` (`hot_seat`) · `INDIVIDUAL` · I4 · `bold_personal`  
- **EN:** Be honest: which completely unfair complaint do you make about your friends that you are literally guilty of doing twice as much?  
- **Hinglish:** Sach bolna — doston ki kaunsi aadat se chidh ke bolte ho, jabki tum khud uska double version ho?

**3.** `ag_b130_sav_03` · `core_20k` · `adult` · `truth_or_dare` (`truth`) · `ALL_PLAYERS` · I4 · `dating_experiences`  
- **EN:** Name the most dramatic 'I'm totally over it' move you or a friend pulled right before proving you were NOT over it.  
- **Hinglish:** Sabse bada 'mujhe koi farak nahi padta' wala naatak batao, jo 2 din mein poori tarah expose ho gaya?

**4.** `ag_b130_sav_04` · `core_20k` · `adult` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I3 · `funny_adult`  
- **EN:** Who is most likely to say 'let's split fairly' while quietly pretending they didn't hear the waiter mention their extra order?  
- **Hinglish:** 'Aaram se split kar lenge' bolke apne extra order pe achanak behra ban jaana kiska talent hai?

**5.** `ag_b130_sav_05` · `core_20k` · `teen` · `finish_the_sentence` (`sentence`) · `PAIR` · I3  
- **EN:** If {target_name} had a brutally honest warning label stuck to their forehead, it would read...  
- **Hinglish:** {target_name} ke maathe pe agar ek sachcha warning label hota, toh uspe pakka likha hota...

**6.** `ag_b130_sav_06` · `core_20k` · `adult` · `rapid_fire` (`rapid`) · `ALL_PLAYERS` · I4 · `15s` · `bold_personal`  
- **EN:** 15 seconds: pick the one player here who should NEVER be trusted to mediate an argument — give one brutal reason!  
- **Hinglish:** 15 sec: kalesh suljhane ke liye is room mein kis ek pe bilkul bharosa nahi karna chahiye — 1 line mein reason do!

**7.** `ag_b130_sav_07` · `core_20k` · `teen` · `truth_or_dare` (`dare`) · `PAIR` · I3 · `15s`  
- **EN:** Give {target_name} a ruthless 15-second 'honest review' as a roommate — one huge flaw, one redeeming perk, zero sugarcoating.  
- **Hinglish:** {target_name} ko 15 sec ka bina makkhan 'roommate review' do — 1 bada flaw, 1 acchi baat!

**8.** `ag_b130_sav_08` · `adult_relationship_5k` · `adult` · `most_likely_to` (`nomination`) · `COUPLE_VS_COUPLE` · I4 · `mixed_group_relationship`  
- **EN:** Between {couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2}, which couple is most likely to insist 'we never fight' while silently stewing for three days?  
- **Hinglish:** {couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2} — kaunsa couple 'humara kabhi jhagda nahi hota' bolke 3 din cold war chalata hai?

**9.** `ag_b130_sav_09` · `core_20k` · `adult` · `five_second_rule` (`five_second`) · `INDIVIDUAL` · I3 · `5s` · `dating_experiences`  
- **EN:** Name 3 red flags this exact generation ignores the second someone looks good in black.  
- **Hinglish:** 3 aise red flags batao jo black outfit dekhne ke baad achanak kisi ko nahi dikhte!

**10.** `ag_b130_sav_10` · `core_20k` · `teen` · `friendship_test` (`preference`) · `PAIR` · I2  
- **EN:** What instantly sets off {target_name}'s inner dramatic movie villain?  
- **Hinglish:** Kis chhoti si baat pe {target_name} ke andar ka Bollywood villain turant jaag jaata hai?
- **Options EN:** Being interrupted mid-story | Someone touching their seat | Being told 'just calm down' | A spoiler dropped casually  
- **Options Hinglish:** Story ke beech tok dena | Apni seat pe koi baithe | Koi bole 'chill kar' | Casual spoiler mil jaana

### Romantic (`04_romantic.jsonl`)

**1.** `ag_b130_rom_01` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`truth`) · `PAIR` · I3 · `couple_romantic_questions`  
- **EN:** {player_name}, what tiny thing {partner_name} does without noticing makes the room feel warmer for you right away?  
- **Hinglish:** {player_name}, {partner_name} bina notice kiye kaunsi chhoti harkat karte hain jisse tumhe turant pyaar aa jaata hai?

**2.** `ag_b130_rom_02` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`dare`) · `PAIR` · I3 · `romantic_dares_kissing` · contact=`forehead_cheek_kiss` (voluntary)  
- **EN:** Optional if you both want (skip anytime, zero penalty): {player_name} whispers one sincere compliment in {partner_name}'s ear and shares a slow forehead kiss.  
- **Hinglish:** Optional — agar dono ka mann ho (kabhi bhi skip kar sakte ho): {player_name} {partner_name} ke kaan mein ek sacchi tareef bolke pyaari forehead kiss de.

**3.** `ag_b130_rom_03` · `adult_relationship_5k` · `adult` · `most_likely_to` (`nomination`) · `COUPLE_VS_COUPLE` · I3 · `multi_couple_challenges`  
- **EN:** Which couple is most likely to ditch a loud party early just to talk for three hours on a quiet terrace — {couple_1_player_1} & {couple_1_player_2} or {couple_2_player_1} & {couple_2_player_2}?  
- **Hinglish:** {couple_1_player_1} & {couple_1_player_2} ya {couple_2_player_1} & {couple_2_player_2} — kaunsa couple loud party se nikal ke chhat pe 3 ghante baatein karne waala hai?

**4.** `ag_b130_rom_04` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`dare`) · `MULTI_PAIR` · I3 · `30s` · `creative_couple_activities`  
- **EN:** 30 seconds! {couple_1_player_1} & {couple_1_player_2} and {couple_2_player_1} & {couple_2_player_2} each recreate the exact moment they first spoke — everyone else votes which story got exaggerated!  
- **Hinglish:** 30 sec! {couple_1_player_1} & {couple_1_player_2} aur {couple_2_player_1} & {couple_2_player_2} apni pehli baat-cheet ka scene act karke dikhao — baaki sab vote karenge kiski story mein zyada masala laga!

**5.** `ag_b130_rom_05` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`truth`) · `PAIR` · I4 · `couple_romantic_questions`  
- **EN:** {player_name}, tell the room the exact split-second you realized {partner_name} wasn't just fun to talk to — you actually had it bad.  
- **Hinglish:** {player_name}, woh exact moment batao jab laga ki {partner_name} sirf acche nahi lagte — ab toh dil pakka phans chuka hai!

**6.** `ag_b130_rom_06` · `adult_relationship_5k` · `adult` · `rapid_fire` (`rapid`) · `MULTI_PAIR` · I3 · `10s` · `relationship_compatibility`  
- **EN:** Count of 3! {couple_1_player_1} & {couple_1_player_2} and {couple_2_player_1} & {couple_2_player_2}: shout who usually apologizes first after a petty fight — match = 1 point, tie goes to loudest cheer!  
- **Hinglish:** 1-2-3! {couple_1_player_1} & {couple_1_player_2} aur {couple_2_player_1} & {couple_2_player_2} ek saath bolo — chhoti fight ke baad pehle sorry kaun bolta hai? Match = 1 point, tie pe audience taali!

**7.** `ag_b130_rom_07` · `adult_relationship_5k` · `adult` · `hot_seat` (`hot_seat`) · `PAIR` · I3 · `romantic_memories`  
- **EN:** Unedited truth: on your first real hangout with {partner_name}, what smooth move did you try that completely backfired?  
- **Hinglish:** Bina filter sach: {partner_name} ke saath pehli mulaqat pe kaunsi smooth line/move try ki jo ulti pad gayi?

**8.** `ag_b130_rom_08` · `core_20k` · `adult` · `never_have_i_ever` (`statement`) · `ALL_PLAYERS` · I4 · `romantic_flirting`  
- **EN:** Never have I ever caught myself grinning in the middle of a crowded room purely because one specific person walked in.  
- **Hinglish:** Maine kabhi bhari bheed mein sirf ek khaas insaan ko andar aate dekh ke achanak smile nahi dabai.

**9.** `ag_b130_rom_09` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`dare`) · `PAIR` · I3 · `10s` · `creative_couple_activities` · contact=`hug` (voluntary)  
- **EN:** Optional (skip anytime, zero penalty): hold eye contact for ten seconds without laughing — whoever smiles first owes the other a warm hug.  
- **Hinglish:** Optional — agar dono ka mann ho (kabhi bhi skip kar sakte ho): 10 sec bina hase eye contact! Jo pehle muskuraye, dusre ko warm hug milega.

**10.** `ag_b130_rom_10` · `adult_relationship_5k` · `adult` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I2 · `mixed_group_relationship`  
- **EN:** Who puts on an effortless 'I'm totally chill' act while obviously being the biggest hopeless romantic in this room?  
- **Hinglish:** Bahar se 'main toh super chill hoon' banke andar se sabse bada filmi romantic kaun hai?

### Spicy (`05_spicy.jsonl`)

**1.** `ag_b130_spi_01` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`dare`) · `PAIR` · I5 · `romantic_dares_kissing` · contact=`lip_kiss` (voluntary)  
- **EN:** Optional — if you both lean in: {player_name} and {partner_name} share an unhurried lip kiss. Zero timer, zero pressure, skip anytime.  
- **Hinglish:** Optional — agar dono ka mann ho: {player_name} aur {partner_name} ek slow lip kiss share karein. Koi timer nahi, kabhi bhi skip kar sakte ho.

**2.** `ag_b130_spi_02` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`truth`) · `PAIR` · I5 · `bold_relationship_questions`  
- **EN:** {player_name}, stop playing safe: tell {partner_name} the boldest late-night fantasy plan you've pictured with them — out loud here, or in their ear!  
- **Hinglish:** {player_name}, safe khelna band karo! {partner_name} ke saath apna sabse bold after-party fantasy plan batao — abhi yahin ya kaan mein!

**3.** `ag_b130_spi_03` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`dare`) · `MULTI_PAIR` · I5 · `multi_couple_challenges` · contact=`lip_kiss` (voluntary)  
- **EN:** Optional — both couples, your OWN partner only (skip anytime!): {couple_1_player_1} & {couple_1_player_2} and {couple_2_player_1} & {couple_2_player_2} share a kiss on three.  
- **Hinglish:** Optional — sirf agar sab comfortable hon: count of 3 pe {couple_1_player_1} & {couple_1_player_2} aur {couple_2_player_1} & {couple_2_player_2} apne-apne partner ke saath kiss share karein — kabhi bhi skip kar sakte ho.

**4.** `ag_b130_spi_04` · `core_20k` · `adult` · `never_have_i_ever` (`statement`) · `ALL_PLAYERS` · I4 · `dating_experiences`  
- **EN:** Never have I ever made the first bold move before waiting for 'a better moment' — and shocked myself with how well it worked.  
- **Hinglish:** Maine kabhi 'perfect moment' ka wait kiye bina bold first move maarke khud ko shock nahi kiya.

**5.** `ag_b130_spi_05` · `core_20k` · `adult` · `would_you_rather` (`dilemma`) · `ALL_PLAYERS` · I4 · `bold_personal`  
- **EN:** Would you rather hold intense flirty eye contact across a crowded room for ten minutes, or get pulled aside for one unmistakable line as the night ends?  
- **Hinglish:** Kismein zyada spark hai: bheed mein 10 min intense eye contact, ya nikalte waqt side mein bula ke ek seedhi flirty line?
- **Options EN:** Ten-minute eye contact | One unmistakable goodbye line  
- **Options Hinglish:** 10 min intense eye contact | Nikalte waqt ek bold line

**6.** `ag_b130_spi_06` · `adult_relationship_5k` · `adult` · `hot_seat` (`hot_seat`) · `PAIR` · I5 · `bold_relationship_questions`  
- **EN:** No dodging: what exact look, voice drop, or move from {partner_name} immediately makes you want this party to end ten minutes early?  
- **Hinglish:** Sach bolna: {partner_name} ka kaunsa look, aawaaz ka tone ya move dekh ke lagta hai — 'bas, ab yeh party jaldi khatam ho'?

**7.** `ag_b130_spi_07` · `core_20k` · `adult` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I4 · `bold_personal`  
- **EN:** Who here acts completely innocent all evening right up until they effortlessly win over the entire room's crush?  
- **Hinglish:** Poori shaam seedha-saada act karke last mein sabka crush aaram se le udna kiska move hai?

**8.** `ag_b130_spi_08` · `core_20k` · `adult` · `rapid_fire` (`rapid`) · `INDIVIDUAL` · I4 · `10s` · `romantic_flirting`  
- **EN:** 10 seconds! Drop the boldest flirty line you've actually used out loud — no censoring, let the room score it out of 10!  
- **Hinglish:** 10 second! Apni sabse bold flirty line bolo jo sach mein maari ho — room 1–10 score dega!

**9.** `ag_b130_spi_09` · `core_20k` · `adult` · `wrong_answers_only` (`wrong_answer`) · `ALL_PLAYERS` · I4 · `funny_adult`  
- **EN:** Wrong answers only: What do two people actually mean when they disappear together 'just to grab fresh air for five minutes'?  
- **Hinglish:** Wrong answers only: Jab do log bolte hain 'bas 5 minute terrace pe hawa khane ja rahe hain', toh actually kya scene hota hai?

**10.** `ag_b130_spi_10` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`truth`) · `PAIR` · I4 · `couple_romantic_questions`  
- **EN:** {player_name}, confess one flirty moment you had with {partner_name} in public that nobody around you noticed at the time.  
- **Hinglish:** {player_name}, ek aisa flirty moment batao jo {partner_name} ke saath public mein hua aur aas-paas kisi ko bhanak tak nahi lagi!

### Awkward (`06_awkward.jsonl`)

**1.** `ag_b130_awk_01` · `core_20k` · `adult` · `truth_or_dare` (`truth`) · `ALL_PLAYERS` · I3 · `awkward_confessions`  
- **EN:** Who caught you mid-celebration over something totally petty — and how badly did you try to play it cool?  
- **Hinglish:** Kisi ne tumhe bilkul chhoti baat pe over-celebrate karte hue pakad liya ho — cover up kitna ganda fail hua tha?

**2.** `ag_b130_awk_02` · `core_20k` · `teen` · `truth_or_dare` (`truth`) · `INDIVIDUAL` · I2  
- **EN:** What is the most painfully confident wrong answer you gave out loud before the entire room went dead silent?  
- **Hinglish:** Full confidence ke saath diya hua sabse galat answer kaunsa tha, jiske baad poora room silent ho gaya?

**3.** `ag_b130_awk_03` · `core_20k` · `adult` · `hot_seat` (`hot_seat`) · `PAIR` · I3 · `awkward_confessions`  
- **EN:** What awkward second-hand embarrassment moment did {target_name} witness you survive — and promise never to let you forget?  
- **Hinglish:** Kaunsa full-cringe moment {target_name} ke samne hua tha jiske taane tumhe aaj tak sunne padte hain?

**4.** `ag_b130_awk_04` · `core_20k` · `adult` · `never_have_i_ever` (`statement`) · `ALL_PLAYERS` · I4 · `awkward_confessions`  
- **EN:** Never have I ever gone in for a hug when the other person was clearly going for a handshake — or worse, vice versa.  
- **Hinglish:** Maine kabhi handshake ke badle hug — ya hug ke badle awkward pat-pat — deke apni beizzati nahi karwayi.

**5.** `ag_b130_awk_05` · `core_20k` · `normal` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I2  
- **EN:** Who is most likely to hold a door open for someone way too far away and force them into an awkward half-jog?  
- **Hinglish:** Bahut door se aate insaan ke liye darwaza pakad ke unhe awkward half-jog karwana kiska kaam hai?

**6.** `ag_b130_awk_06` · `core_20k` · `adult` · `finish_the_sentence` (`sentence`) · `ALL_PLAYERS` · I3 · `awkward_confessions`  
- **EN:** This entire room went dead awkward the exact second someone casually dropped...  
- **Hinglish:** Poora room ek second mein full awkward silent ho gaya, jab achanak kisi ne bol diya...

**7.** `ag_b130_awk_07` · `core_20k` · `teen` · `five_second_rule` (`five_second`) · `INDIVIDUAL` · I2 · `5s`  
- **EN:** Name 3 things that instantly turn a silent lift ride into a psychological thriller.  
- **Hinglish:** 3 aisi cheezein jo ek silent lift ko turant thriller movie bana deti hain!

**8.** `ag_b130_awk_08` · `core_20k` · `teen` · `two_truths_and_a_lie` (`theme`) · `INDIVIDUAL` · I2  
- **EN:** Theme: Public cringe — two real disasters you survived and one fake meltdown. Group votes which one never happened!  
- **Hinglish:** Theme: Public cringe — 2 asli kaand aur 1 fake meltdown sunao. Group vote karega kaunsa jhoot tha!

**9.** `ag_b130_awk_09` · `core_20k` · `normal` · `wrong_answers_only` (`wrong_answer`) · `ALL_PLAYERS` · I2  
- **EN:** Wrong answers only: Smooth exit line when you accidentally walk into the middle of two relatives arguing.  
- **Hinglish:** Wrong answers only: Do relatives ki behas ke beech galti se ghus jaane pe sabse smooth exit line kya hai?

**10.** `ag_b130_awk_10` · `core_20k` · `adult` · `truth_or_dare` (`dare`) · `PAIR` · I3 · `15s` · `awkward_confessions`  
- **EN:** Re-enact for 15 seconds the most awkward goodbye you've ever survived — {target_name} plays the confused other person.  
- **Hinglish:** 15 sec acting: apna sabse awkward goodbye recreate karo — {target_name} confused dusre insaan ka role play karenge!

### Deep (`07_deep.jsonl`)

**1.** `ag_b130_dee_01` · `core_20k` · `teen` · `hot_seat` (`hot_seat`) · `INDIVIDUAL` · I3  
- **EN:** What belief about yourself did you outgrow this year that made your life noticeably lighter?  
- **Hinglish:** Iss saal apne baare mein kaunsi purani soch chhod di jiske baad sach mein halka lagne laga?

**2.** `ag_b130_dee_02` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`truth`) · `PAIR` · I4 · `couple_romantic_questions`  
- **EN:** {player_name}, when everything around you feels messy, what small habit of {partner_name}'s brings you right back to calm?  
- **Hinglish:** {player_name}, jab sab kuch messy lagta hai, {partner_name} ki kaunsi ek chhoti baat tumhe turant calm kar deti hai?

**3.** `ag_b130_dee_03` · `core_20k` · `adult` · `truth_or_dare` (`truth`) · `PAIR` · I4 · `deep_intimate`  
- **EN:** {player_name}, what is one honest worry about your future you've only trusted {target_name} enough to hint at?  
- **Hinglish:** {player_name}, future ka woh ek darr kya hai jo sirf {target_name} ko thoda-thoda batane ki himmat hui hai?

**4.** `ag_b130_dee_04` · `core_20k` · `teen` · `finish_the_sentence` (`sentence`) · `ALL_PLAYERS` · I3  
- **EN:** Most people meet my loud, joking version first — what takes them a long time to notice is...  
- **Hinglish:** Sab pehle mera joker wala side dekhte hain — jo baat notice karne mein logon ko bahut time lagta hai, woh hai...

**5.** `ag_b130_dee_05` · `core_20k` · `adult` · `never_have_i_ever` (`statement`) · `ALL_PLAYERS` · I4 · `deep_intimate`  
- **EN:** Never have I ever drifted apart from someone I genuinely loved as a friend and still wondered whose turn it was to reach out.  
- **Hinglish:** Maine kabhi kisi close dost se door jaake yeh nahi socha — 'pehle call usko karna tha ya mujhe?'

**6.** `ag_b130_dee_06` · `core_20k` · `adult` · `truth_or_dare` (`truth`) · `PAIR` · I4 · `deep_intimate`  
- **EN:** Tell {target_name} one tough moment where they showed up for you — and maybe never realized how much it saved your day.  
- **Hinglish:** {target_name} ko woh ek mushkil din yaad dilao jab unhone saath diya tha — shayad unhe khud nahi pata kitna fark pada tha.

**7.** `ag_b130_dee_07` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`truth`) · `PAIR` · I5 · `bold_relationship_questions`  
- **EN:** What scary, brutally honest conversation with {partner_name} did you put off forever — that ended up saving or deepening everything between you?  
- **Hinglish:** Kaunsi mushkil sachchi baat {partner_name} se bolne mein bahut darr lag raha tha — par bolne ke baad sab kuch aur gehra ho gaya?

**8.** `ag_b130_dee_08` · `core_20k` · `adult` · `two_truths_and_a_lie` (`theme`) · `INDIVIDUAL` · I3 · `deep_intimate`  
- **EN:** Theme: Silent turning points — share two real moments that changed your path and one invented crossroads. Group guesses the fake!  
- **Hinglish:** Theme: Silent turning points — 2 asli moments jinhone raasta badal diya, aur 1 fake kahani. Group guess karega!

**9.** `ag_b130_dee_09` · `core_20k` · `adult` · `hot_seat` (`hot_seat`) · `ALL_PLAYERS` · I4 · `deep_intimate`  
- **EN:** Looking strictly at the people sitting here tonight: who has known the most different versions of you?  
- **Hinglish:** Aaj is room mein jitne log baithe hain — tumhare sabse zyada alag-alag versions kisne dekhe hain?

**10.** `ag_b130_dee_10` · `core_20k` · `normal` · `finish_the_sentence` (`sentence`) · `ALL_PLAYERS` · I2  
- **EN:** One thing I finally stopped apologizing for — and honestly felt instantly lighter — is...  
- **Hinglish:** Ek cheez jiske liye maine finally sorry bolna chhod diya, woh hai...

### Chaotic (`08_chaotic.jsonl`)

**1.** `ag_b130_cha_01` · `core_20k` · `normal` · `truth_or_dare` (`dare`) · `TEAM` · I3 · `20s`  
- **EN:** 20 seconds! Both teams invent a completely useless safety briefing for surviving this exact group tonight — best applause wins!  
- **Hinglish:** 20 sec! Dono teams is exact group ke saath survive karne ki ek useless safety briefing do — jiske liye sabse tez taali baje, woh team jeetegi!

**2.** `ag_b130_cha_02` · `core_20k` · `teen` · `wrong_answers_only` (`wrong_answer`) · `ALL_PLAYERS` · I2  
- **EN:** Wrong answers only: What secret pact does this exact group hold every single time nobody is looking?  
- **Hinglish:** Wrong answers only: Jab koi nahi dekh raha hota, iss group ka kaunsa secret kaand chal raha hota hai?

**3.** `ag_b130_cha_03` · `core_20k` · `teen` · `truth_or_dare` (`dare`) · `SUBGROUP` · I3 · `15s`  
- **EN:** Plot twist! {selected_subgroup} have 15 seconds to secretly pick ONE banned everyday word for 2 rounds and write it down hidden — first player to say it must speak in movie-trailer voice next round!  
- **Hinglish:** Plot twist! {selected_subgroup} 15 sec mein chupke se 1 normal word ban karke chhupa ke likho agle 2 rounds ke liye — jo pehle bole, woh next round movie-trailer voice mein baat karega!

**4.** `ag_b130_cha_04` · `core_20k` · `teen` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I2  
- **EN:** Who is most likely to somehow get elected mayor of a random village within 24 hours of stepping off a bus?  
- **Hinglish:** Bus se utarte hi 24 ghante mein kisi gaon ka sarpanch ban jaane ki capability kiske paas hai?

**5.** `ag_b130_cha_05` · `core_20k` · `adult` · `truth_or_dare` (`dare`) · `COUPLE_VS_COUPLE` · I3 · `20s` · `funny_adult`  
- **EN:** 20-second soap opera! {couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2} act out a melodramatic fight over the last blanket — loudest room cheer wins!  
- **Hinglish:** 20 sec soap opera! {couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2} aakhiri blanket ke liye ek full melodramatic fight act karo — jise sabse zyada taali mile, woh jeete!

**6.** `ag_b130_cha_06` · `core_20k` · `teen` · `five_second_rule` (`five_second`) · `INDIVIDUAL` · I3 · `5s`  
- **EN:** Name 3 bizarre crimes this exact friend group could plausibly be framed for.  
- **Hinglish:** 3 aise ajeeb crimes batao jinmein yeh poora group bina wajah phas sakta hai!

**7.** `ag_b130_cha_07` · `core_20k` · `normal` · `would_you_rather` (`dilemma`) · `ALL_PLAYERS` · I2  
- **EN:** Would you rather have a doorbell that plays sad flute music every time, or a mirror that whispers 'interesting choice' whenever you dress up?  
- **Hinglish:** Kya choose karoge: doorbell jo har baar sad flute bajaye, ya mirror jo ready hone pe bole 'interesting choice'?
- **Options EN:** Sad-flute doorbell | Judgmental dressing mirror  
- **Options Hinglish:** Sad flute waali doorbell | Taunt maarta mirror

**8.** `ag_b130_cha_08` · `core_20k` · `teen` · `rapid_fire` (`rapid`) · `ALL_PLAYERS` · I2 · `20s`  
- **EN:** Fast round! Assign every player in this room a chaotic fictional dhaba or cafe name based on tonight's energy.  
- **Hinglish:** Fast round! Aaj ki energy dekh ke room mein sabko ek crazy fictional dhaba/cafe ka naam do!

**9.** `ag_b130_cha_09` · `core_20k` · `normal` · `truth_or_dare` (`dare`) · `SUBGROUP` · I2 · `15s`  
- **EN:** {selected_subgroup} become live commentary hosts for 15 seconds narrating whatever tiny thing the rest of the room is doing right now.  
- **Hinglish:** {selected_subgroup} 15 sec live commentator ban jaao — baaki sab jo bhi chhoti harkat kar rahe hain, stadium style narrate karo!

**10.** `ag_b130_cha_10` · `core_20k` · `adult` · `two_truths_and_a_lie` (`theme`) · `INDIVIDUAL` · I3 · `funny_adult`  
- **EN:** Theme: Unbelievable coincidences — share two bizarre true stories and one pure fever-dream bluff. Room votes the fake!  
- **Hinglish:** Theme: Ajeeb ittefaq — 2 sach mein weird kisse aur 1 full fever-dream jhoot sunao. Room vote karega kaunsa fake hai!

### Competitive (`09_competitive.jsonl`)

**1.** `ag_b130_com_01` · `adult_relationship_5k` · `adult` · `rapid_fire` (`rapid`) · `COUPLE_VS_COUPLE` · I3 · `10s` · `couple_vs_couple_competitions`  
- **EN:** 10s sync! On count of 3, each couple ({couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2}) shouts the ONE habit that annoys their partner most. Match = 1 pt; tie = sudden-death shout of their first-date spot!  
- **Hinglish:** 10s sync! 1-2-3 pe {couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2} bolo — partner ki kaunsi aadat sabse zyada irritate karti hai? Match = 1 pt, tie pe first-date jagah chilla ke tiebreak!

**2.** `ag_b130_com_02` · `core_20k` · `normal` · `five_second_rule` (`five_second`) · `TEAM` · I2 · `5s`  
- **EN:** Team relay (5s each)! Name 3 things you can't stop yourself from saying during a power cut. First team to freeze loses; tie = bonus round naming 3 excuses you use in peak heat!  
- **Hinglish:** Team relay (5s each)! Light jaate hi muh se nikalne waali 3 lines bolo. Jo team atak gayi woh haari — tie pe 3 garmi ke bahane!

**3.** `ag_b130_com_03` · `adult_relationship_5k` · `adult` · `most_likely_to` (`nomination`) · `COUPLE_VS_COUPLE` · I3 · `15s` · `couple_vs_couple_competitions`  
- **EN:** Which couple is most likely to beat an escape room first — {couple_1_player_1} & {couple_1_player_2} or {couple_2_player_1} & {couple_2_player_2}? 15s vote: winner gets 1 pt; tie breaks on whoever spots 3 green things in the room first!  
- **Hinglish:** 15s vote: {couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2} — escape room pehle kaun todega? Winner = 1 pt; tie pe room ki 3 green cheezein pehle gino!

**4.** `ag_b130_com_04` · `core_20k` · `teen` · `rapid_fire` (`rapid`) · `PAIR` · I2 · `30s`  
- **EN:** Duel (30s cap): {player_name} vs {target_name} take turns naming movies/shows with NO letter 'A'. Repeat or pause 3s = lose (1 pt winner); tie at 30s = one rapid 'S' round!  
- **Hinglish:** Duel (30s)! {player_name} vs {target_name} bina letter 'A' waali movies gino. Repeat ya 3s gap = haar (winner 1 pt); tie pe letter 'S' round!

**5.** `ag_b130_com_05` · `core_20k` · `normal` · `rapid_fire` (`rapid`) · `PAIR` · I2 · `20s`  
- **EN:** 20s poker-face duel! {player_name} vs {target_name} trade ridiculous exaggerated compliments one by one. First to crack a smile or pause 3s loses (opponent 1 pt); tie at 20s = both score 1 pt!  
- **Hinglish:** 20s poker-face duel! {player_name} vs {target_name} ek-ek absurd over-the-top tareef feko! Pehle hasa/3s atka = haar (1 pt winner); tie pe dono ko 1 pt!

**6.** `ag_b130_com_06` · `adult_relationship_5k` · `adult` · `rapid_fire` (`rapid`) · `MULTI_PAIR` · I3 · `15s` · `relationship_compatibility`  
- **EN:** 15s finger-guess! For {couple_1_player_1} & {couple_1_player_2} and {couple_2_player_1} & {couple_2_player_2}: on 3, each player rates THEMSELVES (1–5) while their partner guesses that number! Closest match wins 2 pts (exact = 3 pts); tie = fastest couple to yell their anniversary/first-meet month wins!  
- **Hinglish:** 15s finger-guess! 1-2-3 pe {couple_1_player_1} & {couple_1_player_2} aur {couple_2_player_1} & {couple_2_player_2} mein har koi APNI stubbornness (1–5) dikhaye, partner wahi number guess kare! Closest = 2 pts (exact = 3); tie pe jo pehle anniversary/first-meet month bole woh jeetega!

**7.** `ag_b130_com_07` · `core_20k` · `teen` · `rapid_fire` (`rapid`) · `INDIVIDUAL` · I3 · `15s`  
- **EN:** 15s blitz! Name 5 things inside this room WITHOUT turning your head. Score 5 = 2 pts; 3–4 = 1 pt; tie/short = sudden-death 1 extra item!  
- **Hinglish:** 15s blitz! Gardan ghumaye bina is room ki 5 cheezein batao. 5 = 2 pts, 3–4 = 1 pt; tie pe 1 extra item fastest win!

**8.** `ag_b130_com_08` · `core_20k` · `normal` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I2 · `10s`  
- **EN:** Who is most likely to say 'it's just for fun!' right before turning Ludo/UNO into an Olympic final? 10s point on 3: most votes = 1 pt; tie = rock-paper-scissors!  
- **Hinglish:** 10s vote on 3: 'arre sirf timepass hai!' bolke Ludo/UNO ko Olympic final kaun banata hai? Most votes = 1 pt; tie pe RPS!

**9.** `ag_b130_com_09` · `core_20k` · `normal` · `rapid_fire` (`rapid`) · `TEAM` · I2 · `20s`  
- **EN:** Team lightning pitch (20s)! Each team gets 10s to rename this night's group like a Bollywood movie title — judges pick winner (2 pts); tie = loudest chant wins!  
- **Hinglish:** Team battle (20s)! Har team 10s mein aaj ki raat ko Bollywood film ka title de — best title = 2 pts; tie pe sabse tez cheering!

**10.** `ag_b130_com_10` · `core_20k` · `teen` · `five_second_rule` (`five_second`) · `PAIR` · I3 · `5s`  
- **EN:** Speed clash! {player_name} vs {target_name}: 5s to name 3 excuses for being late — zero overlap allowed! First to stall loses (1 pt winner); tie = 5s bonus word battle!  
- **Hinglish:** Speed clash! {player_name} vs {target_name}: 5s mein late hone ke 3 alag bahane bolo! Pehle atka = haar (1 pt winner); tie pe 1 extra bahana!

### Wholesome (`10_wholesome.jsonl`)

**1.** `ag_b130_who_01` · `core_20k` · `normal` · `truth_or_dare` (`truth`) · `PAIR` · I1  
- **EN:** Tell {target_name} one small behind-the-scenes thing they did for you recently that you noticed, even if you forgot to say thanks.  
- **Hinglish:** {target_name} ne chupchaap kaunsi chhoti help ki thi jo tumne notice ki, par shayad thank you bolna reh gaya?

**2.** `ag_b130_who_02` · `core_20k` · `normal` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I1  
- **EN:** Who in this room always makes sure nobody walks home alone or leaves feeling left out?  
- **Hinglish:** Iss room mein kaun hamesha dhyaan rakhta hai ki koi akela ya left-out feel na kare?

**3.** `ag_b130_who_03` · `core_20k` · `normal` · `truth_or_dare` (`dare`) · `PAIR` · I1 · `10s`  
- **EN:** Give {target_name} a genuinely loud 10-second hypeman intro celebrating one real reason people love having them around.  
- **Hinglish:** 10 sec mein {target_name} ka stadium-level hype intro do — ek real reason ke saath ki sabko unki company kyun pasand hai!

**4.** `ag_b130_who_04` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`truth`) · `PAIR` · I2 · `romantic_memories`  
- **EN:** {player_name}, pick one boring everyday chore that instantly feels ten times better when you're doing it with {partner_name}.  
- **Hinglish:** {player_name}, kaunsa boring roz ka kaam {partner_name} ke saath karte hi 10x better lagta hai?

**5.** `ag_b130_who_05` · `core_20k` · `normal` · `truth_or_dare` (`truth`) · `PAIR` · I1  
- **EN:** Share one time {target_name} defended you behind your back — or backed up your wild idea when nobody else did.  
- **Hinglish:** Ek pal batao jab {target_name} ne tumhare peeth peeche tumhara support kiya ya tumhari crazy side li!

**6.** `ag_b130_who_06` · `core_20k` · `teen` · `finish_the_sentence` (`sentence`) · `PAIR` · I1  
- **EN:** The one thing I always trust {target_name} to handle calmly when everyone else is panicking is...  
- **Hinglish:** Jab baaki sab panic kar rahe hon, ek cheez jo sirf {target_name} calm rehke sambhaal lenge, woh hai...

**7.** `ag_b130_who_07` · `core_20k` · `normal` · `friendship_test` (`preference`) · `PAIR` · I1  
- **EN:** What instantly recharges {target_name} after the longest, most draining week ever?  
- **Hinglish:** Lambe thaka dene waale week ke baad {target_name} ki battery sabse fast kis cheez se charge hoti hai?
- **Options EN:** Long drive with loud music | Uninterrupted 10-hour sleep | Good food with close people | Zero plans, cozy couch  
- **Options Hinglish:** Loud music waali long drive | Bina alarm 10 ghante ki neend | Apnon ke saath badhiya khana | Zero plans aur blanket

**8.** `ag_b130_who_08` · `core_20k` · `teen` · `truth_or_dare` (`dare`) · `SUBGROUP` · I2 · `15s`  
- **EN:** {selected_subgroup} have 15 seconds to invent a 3-word group motto that sums up why tonight's crew hits different!  
- **Hinglish:** {selected_subgroup} ke paas 15 sec hain: iss group ke liye 3-word motto banao jo aaj ki vibe pakde!

**9.** `ag_b130_who_09` · `adult_relationship_5k` · `adult` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I1 · `mixed_group_relationship`  
- **EN:** Who makes any brand-new plus-one feel like they've been part of this circle for years within ten minutes?  
- **Hinglish:** Naye aaye kisi plus-one ko 10 min mein apna bana lena kiska natural superpower hai?

**10.** `ag_b130_who_10` · `core_20k` · `normal` · `finish_the_sentence` (`sentence`) · `PAIR` · I1  
- **EN:** The moment I knew {target_name} was going to be in my corner for a long time was when...  
- **Hinglish:** Jis pal laga ki {target_name} ke saath dosti sach mein lambe time tak tikegi, woh tha jab...

### Nostalgic (`11_nostalgic.jsonl`)

**1.** `ag_b130_nos_01` · `core_20k` · `normal` · `truth_or_dare` (`truth`) · `PAIR` · I1  
- **EN:** What shared inside joke between you and {target_name} makes zero sense to anyone else sitting in this room?  
- **Hinglish:** Tumhare aur {target_name} ke beech kaunsa inside joke hai jo baaki logon ko bilkul samajh nahi aayega?

**2.** `ag_b130_nos_02` · `core_20k` · `normal` · `never_have_i_ever` (`statement`) · `ALL_PLAYERS` · I1  
- **EN:** Never have I ever made a dramatic secret promise with a childhood friend that neither of us ever followed through on.  
- **Hinglish:** Maine kabhi bachpan ke dost se koi dramatic pinky-promise karke usko poori tarah bhool jaane ka kaam nahi kiya.

**3.** `ag_b130_nos_03` · `core_20k` · `teen` · `this_or_that` (`binary`) · `ALL_PLAYERS` · I1  
- **EN:** Unexpected heavy-rain school holiday morning vs the very last bell before summer vacation?  
- **Hinglish:** Subah achanak bhaari baarish waali school chhutti vs summer vacation se pehle ki aakhiri ghanti?
- **Options EN:** Sudden rainy-day holiday | Last bell before summer break  
- **Options Hinglish:** Baarish waali surprise chhutti | Summer vacation ki last bell

**4.** `ag_b130_nos_04` · `core_20k` · `teen` · `finish_the_sentence` (`sentence`) · `PAIR` · I2  
- **EN:** If we ever told {target_name}'s younger self one shocking spoiler about tonight's crew, they'd laugh hardest at...  
- **Hinglish:** Agar chhote {target_name} ko aaj iss group ke baare mein ek spoiler de dein, toh sabse zyada hasi iss baat pe aayegi ki...

**5.** `ag_b130_nos_05` · `core_20k` · `normal` · `two_truths_and_a_lie` (`theme`) · `INDIVIDUAL` · I2  
- **EN:** Theme: Childhood misadventures — two real tiny rebellions you pulled off as a kid and one believable fake. Group guesses the lie!  
- **Hinglish:** Theme: Bachpan ke kaand — 2 asli shaitaaniyaan aur 1 smart fake kahani batao. Group guess karega!

**6.** `ag_b130_nos_06` · `adult_relationship_5k` · `adult` · `truth_or_dare` (`truth`) · `PAIR` · I3 · `romantic_memories`  
- **EN:** {player_name}, reveal one tiny random detail from the first long evening you spent with {partner_name} that you still remember vividly.  
- **Hinglish:** {player_name}, {partner_name} ke saath pehli lambi shaam ki woh ek chhoti random detail batao jo aaj bhi bilkul yaad hai.

**7.** `ag_b130_nos_07` · `core_20k` · `normal` · `friendship_test` (`preference`) · `PAIR` · I1  
- **EN:** What was {target_name}'s peak afternoon ritual right after getting home from school?  
- **Hinglish:** School se ghar aate hi {target_name} ka sabse pakka afternoon ritual kya hota tha?
- **Options EN:** Bag flung, straight to TV | Raided the kitchen immediately | Slept till 6 PM flat | Changed into playground clothes fast  
- **Options Hinglish:** Bag phenk ke seedha TV | Seedha kitchen pe attack | 6 baje tak pakki neend | Turant khelne nikal jaana

**8.** `ag_b130_nos_08` · `core_20k` · `teen` · `truth_or_dare` (`dare`) · `PAIR` · I2 · `20s`  
- **EN:** 20-second remix! {player_name} and {target_name} each drop their side of the same old memory in one breath — the room votes who is exaggerating more!  
- **Hinglish:** 20s showdown! {player_name} aur {target_name} ek hi purani memory apni-apni side se sunao — room vote karega zyada jhoot kaun bol rahe hain!

**9.** `ag_b130_nos_09` · `core_20k` · `normal` · `finish_the_sentence` (`sentence`) · `ALL_PLAYERS` · I2  
- **EN:** The one song that instantly teleports me back to sitting by a train window pretending I'm in a movie is...  
- **Hinglish:** Ek gaana jo bajte hi train ki khidki ke paas full filmy mode yaad dila deta hai, woh hai...

**10.** `ag_b130_nos_10` · `core_20k` · `adult` · `truth_or_dare` (`truth`) · `ALL_PLAYERS` · I3 · `dating_experiences`  
- **EN:** Which chaotic memory from your younger years felt like a total disaster back then — yet still cracks this circle up every single time?  
- **Hinglish:** Purane dinon ka kaunsa scene tab full disaster laga tha par aaj yaad aate hi sabki hansi chhoot jaati hai?

### Icebreaker (`12_icebreaker.jsonl`)

**1.** `ag_b130_ice_01` · `core_20k` · `normal` · `truth_or_dare` (`dare`) · `ALL_PLAYERS` · I1 · `10s`  
- **EN:** 10s point! On three, everyone points at who gives the best first impression in this room — defender gets one smug line!  
- **Hinglish:** 10s vote! 1-2-3 pe sab ishara karo — sabse killer first impression kiska tha? Winner ek smug line bolenge!

**2.** `ag_b130_ice_02` · `core_20k` · `normal` · `rapid_fire` (`rapid`) · `INDIVIDUAL` · I1 · `15s`  
- **EN:** Quickfire! Name one meaningless hill you'll fight to the death over — like optimal fan speed or crisp vs soggy fries.  
- **Hinglish:** Quick intro! Kaunsi ek faltu si baat pe tum full courtroom fight ladoge (jaise fan speed 3 vs 4)?

**3.** `ag_b130_ice_03` · `core_20k` · `normal` · `truth_or_dare` (`dare`) · `PAIR` · I1 · `15s`  
- **EN:** Cold read! Make one bold guess about {target_name}'s personality based purely on tonight's vibe — they reply ONLY 'spot on' or 'way off'!  
- **Hinglish:** Cold read! Sirf aaj ki vibe dekh ke {target_name} ke baare mein 1 bold guess maaro — jawaab sirf 'sahi' ya 'galat'!

**4.** `ag_b130_ice_04` · `core_20k` · `normal` · `five_second_rule` (`five_second`) · `INDIVIDUAL` · I1 · `5s`  
- **EN:** Name 3 green flags you spot within two minutes of meeting someone brand new.  
- **Hinglish:** Kisi naye insaan se milne ke 2 min ke andar kaunse 3 green flags pakad lete ho?

**5.** `ag_b130_ice_05` · `core_20k` · `normal` · `never_have_i_ever` (`statement`) · `ALL_PLAYERS` · I1  
- **EN:** Never have I ever practiced saying a normal sentence in my head three times before speaking up in a new group.  
- **Hinglish:** Maine kabhi naye group mein bolne se pehle ek simple line dimaag mein 3 baar rehearse nahi ki.

**6.** `ag_b130_ice_06` · `core_20k` · `normal` · `two_truths_and_a_lie` (`theme`) · `INDIVIDUAL` · I1  
- **EN:** Theme: Random phases & abandoned hobbies — two things you actually got obsessed with once and one clever fake. Room guesses!  
- **Hinglish:** Theme: Chhode hue shauk — 2 aisi cheezein jinka sach mein bhoot sawaar hua tha, aur 1 smart jhoot. Room pakdega!

**7.** `ag_b130_ice_07` · `core_20k` · `teen` · `this_or_that` (`binary`) · `ALL_PLAYERS` · I1  
- **EN:** Sitting quietly observing everyone for 20 minutes first vs jumping straight into the loudest conversation?  
- **Hinglish:** Pehle 20 min chupchaap sabko observe karna vs seedha sabse loud baat mein kood jaana?
- **Options EN:** Observe quietly first | Jump straight in loud  
- **Options Hinglish:** Pehle chupchaap observe | Seedha loud entry

**8.** `ag_b130_ice_08` · `core_20k` · `normal` · `friendship_test` (`preference`) · `PAIR` · I1  
- **EN:** If {target_name} took over tonight's speakers right now, what plays first?  
- **Hinglish:** Agar aaj speaker ka control {target_name} ke haath mein ho, pehla gaana kis vibe ka bajega?
- **Options EN:** 2000s nostalgic bangers | Chill lo-fi indie | Full-volume dance anthems | Late-night slow classics  
- **Options Hinglish:** 2000s nostalgic hits | Chill lo-fi indie | Full-volume dance bangers | Late-night slow classics

**9.** `ag_b130_ice_09` · `core_20k` · `teen` · `rapid_fire` (`rapid`) · `ALL_PLAYERS` · I1 · `20s`  
- **EN:** Go around fast: point to the person whose energy screams main character in a mystery sitcom!  
- **Hinglish:** Fatafat round! Ishara karo — iss room mein mystery sitcom ka main character kiska vibe hai?

**10.** `ag_b130_ice_10` · `core_20k` · `normal` · `truth_or_dare` (`truth`) · `ALL_PLAYERS` · I1  
- **EN:** What instantly tells you within five minutes that two people who just met are about to become chaotic best friends?  
- **Hinglish:** Sirf 5 min mein kis nishani se pakka lagta hai ki do naye log chaotic best friends banne waale hain?

### Mysterious (`13_mysterious.jsonl`)

**1.** `ag_b130_mys_01` · `core_20k` · `adult` · `hot_seat` (`hot_seat`) · `INDIVIDUAL` · I4 · `bold_personal`  
- **EN:** Dead poker face — true or false ONLY: someone inside this exact room doesn't realize you know one secret about them. No explaining!  
- **Hinglish:** Poker face, sirf TRUE ya FALSE: iss room mein kisi ek ka aisa raaz tumhe pata hai jo usko lagta hai chhupa hai! Explain karna mana hai!

**2.** `ag_b130_mys_02` · `core_20k` · `adult` · `two_truths_and_a_lie` (`theme`) · `INDIVIDUAL` · I3 · `20s` · `bold_personal`  
- **EN:** Theme: Double life clues — two wild real chapters this room never knew about you, and one sleek fake. Group interrogates you for 20s before voting!  
- **Hinglish:** Theme: Secret chapters — 2 real unexpected twists jo kisi ko nahi pata, aur 1 slick fake. 20s sawal-jawaab ke baad vote!

**3.** `ag_b130_mys_03` · `core_20k` · `adult` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I3 · `bold_personal`  
- **EN:** Who is definitely sitting on juicy gossip right now — and secretly enjoying watching nobody else ask about it?  
- **Hinglish:** Abhi iss waqt kaun kisi juicy gossip pe baithe hain aur maje le rahe hain ki kisi ne poochha nahi?

**4.** `ag_b130_mys_04` · `core_20k` · `adult` · `truth_or_dare` (`dare`) · `SUBGROUP` · I4 · `20s` · `bold_personal`  
- **EN:** One-line bluff! {selected_subgroup} each reveal a single mystery clue about tonight's mood — only ONE of them is actually telling the truth. Room guesses the truthteller!  
- **Hinglish:** Bluff round! {selected_subgroup} ek-ek raaz bhari clue do — sirf EK ki baat sach hai! Baaki room guess karega sach kaunsa hai!

**5.** `ag_b130_mys_05` · `core_20k` · `adult` · `never_have_i_ever` (`statement`) · `ALL_PLAYERS` · I4 · `bold_personal`  
- **EN:** Never have I ever played full-time detective on a suspicious detail until I uncovered the truth — and pretended I knew nothing.  
- **Hinglish:** Maine kabhi full CBI ban ke ek shak confirm nahi kiya — aur phir face pe bilkul 'mujhe kya pata' wala mask lagaya.

**6.** `ag_b130_mys_06` · `core_20k` · `adult` · `truth_or_dare` (`dare`) · `PAIR` · I4 · `20s` · `bold_personal`  
- **EN:** Mystery dare (20s)! Drop ONE cryptic 3-word clue about a real past plot twist or secret crush involving your circle. {target_name} gets 3 quick yes/no questions to crack it!  
- **Hinglish:** Mystery dare (20s)! Apne group se jude kisi past plot twist ya secret crush ka 3-word clue do — {target_name} ko 3 quick yes/no sawaal milenge guess karne ke liye!

**7.** `ag_b130_mys_07` · `adult_relationship_5k` · `adult` · `most_likely_to` (`nomination`) · `ALL_PLAYERS` · I3 · `mixed_group_relationship`  
- **EN:** Who is most likely to keep the deadliest poker face if everyone here secretly passed a folded confession note to one player right now?  
- **Hinglish:** Agar sabko chupke se ek confession chit pass karni ho, toh sabse deadly poker face kiska dikhega?

**8.** `ag_b130_mys_08` · `core_20k` · `adult` · `truth_or_dare` (`dare`) · `SUBGROUP` · I4 · `10s` · `bold_personal`  
- **EN:** Alibi game! {selected_subgroup} step aside for 10s to craft one fake rumor about a fictional neighbor — then pitch it separately while the room hunts for the contradiction!  
- **Hinglish:** Alibi round! {selected_subgroup} 10s mein ek fake padosi ki afwaah decide karo — phir alag-alag sunao, room jhoot pakdega!

**9.** `ag_b130_mys_09` · `core_20k` · `normal` · `hot_seat` (`hot_seat`) · `INDIVIDUAL` · I2  
- **EN:** What uncanny coincidence happened to you once that still gives you slight goosebumps whenever you tell it?  
- **Hinglish:** Kaunsa aisa weird coincidence hua hai jiska logic aaj tak nahi mila — aur sunate hi halka goosebump aata hai?

**10.** `ag_b130_mys_10` · `core_20k` · `teen` · `two_truths_and_a_lie` (`theme`) · `ALL_PLAYERS` · I2  
- **EN:** Theme: Almost caught — two real moments you narrowly slipped past trouble and one slick fake. Group interrogates and votes!  
- **Hinglish:** Theme: Baal-baal bache — 2 asli kaand jahan nikal bhaage aur 1 fake story. Group sawal poochh ke guess karega!

