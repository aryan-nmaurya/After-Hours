# After Hours — Live Content Pilot Quality Evaluation

> Historical checkpoint from the previous multilingual workflow. See [current implementation status](IMPLEMENTATION_STATUS.md).

**Pilot Model Primary:** `gemini-3.5-flash-lite` (1 success, 18 transient `503 UNAVAILABLE` failures)  
**Pilot Model Fallback:** `gemini-3.1-flash-lite` (18 successes, 0 failures)  
**JSONL Export:** [generated_pilot_export.jsonl](content/archive/languages/generated_pilot_export.jsonl)  
**Raw Telemetry:** [pilot_metrics.json](file:///c:/Users/aryan/Documents/AfterHours/docs/pilot_metrics.json)

---

## 1. Execution Telemetry & Cost Summary

| Metric | Measured Pilot Value |
|---|---|
| Jobs Completed / Failed | **12 / 0** (across all 4 content allocations) |
| Total Drafts Created (`ReviewStatus.DRAFT`) | **120** (Auto-approved: **0**) |
| Total Localizations Created (`en`, `hi`, `hinglish`) | **360** (`120 x 3`) |
| Duplicates Rejected (Pipeline) | **45** (`26.95%`) |
| Moderation / Safety Rejected (Pipeline) | **2** (`1.2%`) |
| Post-Pilot Updated Screener & Editorial Triage (`120` Drafts) | Accept: **90** | Hold/Revise: **19** | Reject: **11** |
| Total API Calls / Transient Failures | **37** calls / **18** (`48.65%` — recovered via fallback) |
| Prompt / Completion / Total Tokens | **7,254** in / **37,518** out / **44,772** total |
| Measured Elapsed Time & Speed | **269.89s** (`26.7 templates/min`, retry-limited on primary 503s) |
| Actual Pilot Cost (USD, indicative rate table) | **$0.015734** (~1.57 cents) |

### Revised 25,000-Template / 75,000-Localization Estimate (From Measured Pilot Tokens)
Using actual measured averages (**~382** prompt tokens per successful call, **~313** output tokens per drafted template) at flash-lite tier pricing (`$0.10`/1M input, `$0.40`/1M output):
- **Combined Target:** `25,000` unique templates / `75,000` localized entries (`1,000` batches at `batch_size=25`)
- **Estimated Prompt Tokens:** `438,149` | **Estimated Output Tokens:** `8,970,000` | **Estimated Total:** `9,408,149` tokens
- **Revised Indicative Cost:** **$3.63 USD** (or ~`$4.35–$5.50 USD` if duplicate rejection overhead reaches ~25–30% in large batches; switch primary `GEMINI_MODEL` to `gemini-3.1-flash-lite` to avoid `gemini-3.5-flash-lite` `503` retries).

---

## 2. Content Distribution Across Pilot Drafts (`N = 120`)

- **By Allocation (`content_pack:maturity`):** `core_20k:normal` = 30, `core_20k:teen` = 30, `core_20k:adult` = 30, `adult_relationship_5k:adult` = 30.
- **By Game:** `truth_or_dare` (40), `most_likely_to` (20), `never_have_i_ever` (20), `would_you_rather` (10), `hot_seat` (10), `wrong_answers_only` (10), `rapid_fire` (10).
- **By Primary Mood (all 13 represented):** `funny` (24), `spicy` (15), `chaotic` (14), `savage` (13), `mysterious` (9), `romantic` (9), `awkward` (8), `competitive` (7), `reckless` (5), `wholesome` (5), `deep` (5), `nostalgic` (3), `icebreaker` (3).
- **By Intensity (`1..5`):** Level 1 (`8`), Level 2 (`57`), Level 3 (`32`), Level 4 (`17`), Level 5 (`6`).
- **By Targeting Type:** `ALL_PLAYERS` (42), `PAIR` (41), `INDIVIDUAL` (18), `COUPLE_VS_COUPLE` (10), `MULTI_PAIR` (9).
- **By Physical Contact & Relationships:** `none` (104), `lip_kiss` (7), `forehead_cheek_kiss` (6), `light` (2), `hug` (1); relationships: `any` (59), `partners,spouses` (54), `friends`/`best_friends`/`siblings` combinations (7).

---

## 3. Quality, Localization & Safety Evaluation (Findings Before Full 25K Run)

### Strengths
1. **Entertainment & Variety:** Prompts across `Teen`, `Adult`, and `Adult Relationship 5K` are lively, party-ready, and genuinely differentiated from `Normal` mode (e.g., blindfolded kiss guessing `#92`, first-kiss re-enactment `#95`, competitive couple affection `#112`, playful roasts `#51`/`#59`).
2. **All 13 Moods Exercised:** Strong coverage of `Reckless`, `Savage`, `Chaotic`, `Romantic`, `Spicy`, and `Mysterious` without needing artificial duplication.
3. **Deduplication Gate Caught 45 Duplicates Live:** `26.95%` duplicate rejection caught intra-batch & near-duplicate overlap automatically, and moderation blocked `"start a fire"` safely.

### Confirmed Pilot Issues & Hard Fixes Implemented Immediately After Pilot
Inspecting all 120 live templates revealed 5 actionable defects, **all of which are now guarded in [validators.py](file:///c:/Users/aryan/Documents/AfterHours/backend/apps/content/validators.py), [pipeline.py](file:///c:/Users/aryan/Documents/AfterHours/backend/apps/intelligence/pipeline.py), and [gateway.py](file:///c:/Users/aryan/Documents/AfterHours/backend/apps/intelligence/gateway.py) prior to any 25K run**:
1. **Partner-Swapping Dare (`#94`):** *"Both couples must switch partners and give each other a polite kiss on the cheek."* Violates couple-integrity rules. **Rejected & blocked** via new `_PARTNER_SWAP_PATTERNS` rule.
2. **Placeholder <-> `targeting_type` Mismatches (`#32`, `#82`, `#84`, `#88`, `#111`, `#113`):** Templates using `{couple_1_player_1}`/`{couple_2_player_1}` while tagged `PAIR`/`INDIVIDUAL`, or `{target_name}` while tagged `ALL_PLAYERS`. **Rejected & now enforced** strictly in `screen_template_content(..., targeting_type=...)`.
3. **Cross-Game Conceptual Overlap (`#28`, `#31`, `#53`, `#60`):** Four variations of *"trade lives for a day"* passed because `canonical_hash` scopes by `game_id`. Cross-language `en`/`hi`/`hinglish` similarity checking in [pipeline.py](file:///c:/Users/aryan/Documents/AfterHours/backend/apps/intelligence/pipeline.py) now catches semantic repeats across languages.
4. **Uneven Hinglish Naturalness (`#11`–`#20`, `#71`, `#74`):** `most_likely_to` normal prompts left *"Who is most likely to..."* untranslated in Hinglish, and several `adult` prompts used stiff Sanskritized words (*gupt kalpana*, *sarvajanik*). Gateway instructions tightened to mandate conversational urban Hinglish openers.
5. **Cross-Couple Intimacy / Tone Outliers (`#76`, `#79`, `#116`, `#18`):** Flagged/rejected for borderline discomfort or inappropriate `Normal` (`0+`) `cult`/`police` vocabulary (now rejected by `screen_template_content` in `normal` mode).

**Recommendation Before Full 25,000 Generation:** Do **not** launch full generation until reviewing this triage (**90 Accept / 19 Hold / 11 Reject**), approving the revised **~\$3.63–\$5.50** flash-lite budget, and setting primary `GEMINI_MODEL=gemini-3.1-flash-lite` to eliminate the `48.65%` transient `503` rate on `gemini-3.5-flash-lite`.

---

## 4. Complete 120-Template Pilot Review Catalog

### #1 — `gem_core_20k_truth_or_dare_normal_4dcc72d6ac` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'chaotic']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Perform your best dramatic impression of {target_name} for the next two minutes.
- **HI:** अगले दो मिनट के लिए {target_name} की सबसे बेहतरीन ड्रामेटिक मिमिक्री करें।
- **Hinglish:** Agla do minute {target_name} ka best dramatic mimicry karo.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #2 — `gem_core_20k_truth_or_dare_normal_0b7cd68a18` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'funny']`, intensity `3`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Speak in a fake foreign accent until it is your next turn to speak.
- **HI:** जब तक आपकी अगली बारी न आए, तब तक एक नकली विदेशी लहजे में बात करें।
- **Hinglish:** Jab tak tumhari next turn nahi aati, tab tak koi fake foreign accent mein baat karo.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #3 — `gem_core_20k_truth_or_dare_normal_f47df4b151` [HOLD - Revise]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `reckless`, tags `['reckless', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Text your last received message to {friend_name} and add 'I have been waiting for this moment'.
- **HI:** अपनी आखिरी प्राप्त मैसेज {friend_name} को फॉरवर्ड करें और साथ में लिखें 'मैं इसी पल का इंतज़ार कर रहा था'।
- **Hinglish:** Apna last received message {friend_name} ko forward karo aur add karo 'I have been waiting for this moment'.
- **Evaluation:** Borderline forwarding/texting prompt to active circle; rephrase to avoid messaging confusion.

### #4 — `gem_core_20k_truth_or_dare_normal_9dee8bd120` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'chaotic']`, intensity `1`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Walk around the room like a penguin until someone else laughs.
- **HI:** जब तक कोई और हँस न दे, तब तक कमरे में पेंगुइन की तरह चलें।
- **Hinglish:** Jab tak koi aur hasse nahi, tab tak room mein penguin ki tarah chalo.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #5 — `gem_core_20k_truth_or_dare_normal_bf14c8ad0f` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `mysterious`, tags `['mysterious', 'chaotic']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Convince everyone that you are actually a secret agent on a mission.
- **HI:** सबको यकीन दिलाएं कि आप वास्तव में एक मिशन पर निकले गुप्त एजेंट हैं।
- **Hinglish:** Sabko convince karo ki tum sach mein ek secret agent ho mission par.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #6 — `gem_core_20k_truth_or_dare_normal_6b24a11a41` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'chaotic']`, intensity `2`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Sing the chorus of a popular song, but replace all the words with 'meow'.
- **HI:** किसी प्रसिद्ध गाने का कोरस गाएं, लेकिन सभी शब्दों को 'म्याऊ' से बदल दें।
- **Hinglish:** Koi popular song ka chorus gao, lekin saare words ko 'meow' se replace kar do.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #7 — `gem_core_20k_truth_or_dare_normal_b9e9f09f42` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Give everyone in the room a funny, made-up nickname that you must use for the rest of the game.
- **HI:** कमरे में मौजूद हर व्यक्ति को एक मज़ेदार निकनेम दें, जिसे आपको गेम के अंत तक इस्तेमाल करना होगा।
- **Hinglish:** Room mein sabko ek funny nickname do, jo tumhe game ke end tak use karna padega.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #8 — `gem_core_20k_truth_or_dare_normal_398d9e54f0` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Create a dramatic 10-second trailer for your life using only household objects as props.
- **HI:** केवल घर की चीज़ों का उपयोग करके अपने जीवन का 10-सेकंड का ड्रामाटिक ट्रेलर बनाएं।
- **Hinglish:** Sirf ghar ki cheezon ko use karke apni life ka 10-second dramatic trailer banao.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #9 — `gem_core_20k_truth_or_dare_normal_a2f3fad587` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'mysterious']`, intensity `1`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Tell a story about yourself as if you were a famous celebrity.
- **HI:** अपने बारे में एक कहानी ऐसे सुनाएं जैसे कि आप एक प्रसिद्ध सेलिब्रिटी हों।
- **Hinglish:** Apne baare mein ek story sunao jaise ki tum ek famous celebrity ho.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #10 — `gem_core_20k_truth_or_dare_normal_63bd1f5141` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'chaotic']`, intensity `2`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Do your best impression of a robot learning how to dance.
- **HI:** डांस करना सीख रहे एक रोबोट की तरह अपनी बेहतरीन मिमिक्री करें।
- **Hinglish:** Dance seekhte hue robot ki tarah apni best mimicry karke dikhao.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #11 — `gem_core_20k_most_likely_to_normal_8ec5ec1e81` [HOLD - Hinglish]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'competitive']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to survive on a deserted island by eating nothing but snacks?
- **HI:** किसे लगता है कि वह सुनसान द्वीप पर सिर्फ स्नैक्स खाकर जीवित रह सकता है?
- **Hinglish:** Who is most likely to survive on a deserted island by eating sirf snacks?
- **Evaluation:** Untranslated English opener ("Who is most likely to") in Hinglish.

### #12 — `gem_core_20k_most_likely_to_normal_c575d2a3de` [HOLD - Hinglish]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'competitive']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to become a billionaire by inventing something completely useless?
- **HI:** कौन सबसे अधिक संभावना है कि एक बिल्कुल बेकार चीज का आविष्कार करके अरबपति बन जाएगा?
- **Hinglish:** Who is most likely to become a billionaire by inventing something bilkul useless?
- **Evaluation:** Untranslated English opener ("Who is most likely to") in Hinglish.

### #13 — `gem_core_20k_most_likely_to_normal_8900653d48` [HOLD - Hinglish]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `chaotic`, tags `['funny', 'chaotic']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to accidentally join a professional dance crew while grocery shopping?
- **HI:** कौन सबसे अधिक संभावना है कि राशन की खरीदारी करते समय गलती से एक पेशेवर डांस क्रू में शामिल हो जाएगा?
- **Hinglish:** Who is most likely to accidentally join a professional dance crew grocery shopping ke waqt?
- **Evaluation:** Untranslated English opener ("Who is most likely to") in Hinglish.

### #14 — `gem_core_20k_most_likely_to_normal_fa3dfff58e` [HOLD - Hinglish]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `competitive`, tags `['competitive', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to win a gold medal in a sport that doesn't actually exist?
- **HI:** कौन सबसे अधिक संभावना है कि ऐसे खेल में स्वर्ण पदक जीतेगा जो वास्तव में मौजूद ही नहीं है?
- **Hinglish:** Who is most likely to win a gold medal in a sport jo actually exist hi nahi karta?
- **Evaluation:** Untranslated English opener ("Who is most likely to") in Hinglish.

### #15 — `gem_core_20k_most_likely_to_normal_c676fdcdda` [HOLD - Hinglish]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'funny']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['friends', 'best_friends']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to accidentally order a hundred pizzas during a sleepover?
- **HI:** कौन सबसे अधिक संभावना है कि स्लीपओवर के दौरान गलती से सौ पिज्जा ऑर्डर कर देगा?
- **Hinglish:** Who is most likely to accidentally hundred pizzas order kar dega during a sleepover?
- **Evaluation:** Untranslated English opener ("Who is most likely to") in Hinglish.

### #16 — `gem_core_20k_most_likely_to_normal_6b6448133f` [HOLD - Hinglish]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `wholesome`, tags `['wholesome', 'funny']`, intensity `1`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to talk to their pet like it's a fellow human employee?
- **HI:** कौन सबसे अधिक संभावना है कि अपने पालतू जानवर से ऐसे बात करेगा जैसे वह कोई साथी कर्मचारी हो?
- **Hinglish:** Who is most likely to apne pet se aise baat karega jaise wo koi human employee ho?
- **Evaluation:** Untranslated English opener ("Who is most likely to") in Hinglish.

### #17 — `gem_core_20k_most_likely_to_normal_51f9d537b4` [HOLD - Hinglish]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `wholesome`, tags `['wholesome', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['friends', 'best_friends', 'partners']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to forget their own birthday while planning a surprise for someone else?
- **HI:** कौन सबसे अधिक संभावना है कि किसी और के लिए सरप्राइज प्लान करते समय अपना खुद का जन्मदिन भूल जाएगा?
- **Hinglish:** Who is most likely to kisi aur ke liye surprise plan karte waqt apna birthday bhool jayega?
- **Evaluation:** Untranslated English opener ("Who is most likely to") in Hinglish.

### #18 — `gem_core_20k_most_likely_to_normal_247bd4f2dd` [REJECT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'funny']`, intensity `4`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to start a cult dedicated entirely to memes?
- **HI:** कौन सबसे अधिक संभावना है कि पूरी तरह से मीम्स के लिए समर्पित एक कल्ट शुरू करेगा?
- **Hinglish:** Who is most likely to memes ke liye ek dedicated cult shuru karega?
- **Evaluation:** Cult theme inappropriate for Normal (0+) family mode + untranslated Hinglish opener.

### #19 — `gem_core_20k_most_likely_to_normal_ece0fd391f` [HOLD - Hinglish]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'chaotic']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to become a professional travel vlogger by just wandering into the wrong airport gate?
- **HI:** कौन सबसे अधिक संभावना है कि गलत एयरपोर्ट गेट पर भटककर प्रोफेशनल ट्रैवल व्लॉगर बन जाएगा?
- **Hinglish:** Who is most likely to galat airport gate pe bhatak kar professional travel vlogger ban jayega?
- **Evaluation:** Untranslated English opener ("Who is most likely to") in Hinglish.

### #20 — `gem_core_20k_most_likely_to_normal_cd5a1ada9c` [HOLD - Hinglish]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'competitive']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to argue with a GPS in public and actually win the debate?
- **HI:** कौन सबसे अधिक संभावना है कि सार्वजनिक रूप से जीपीएस के साथ बहस करेगा और वास्तव में जीत जाएगा?
- **Hinglish:** Who is most likely to public mein GPS se argue karega aur actually debate jeet jayega?
- **Evaluation:** Untranslated English opener ("Who is most likely to") in Hinglish.

### #21 — `gem_core_20k_would_you_rather_normal_5c7154e4e9` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `would_you_rather` (`dilemma`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `nostalgic`, tags `['nostalgic', 'funny']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft` | Options(EN): ['Relive embarrassment', 'Life narrated']
- **EN:** Would you rather relive your most embarrassing childhood moment or have your life narrated by a hilarious commentator?
- **HI:** क्या आप अपने बचपन के सबसे शर्मनाक पल को फिर से जीना चाहेंगे या चाहेंगे कि आपकी ज़िंदगी का वर्णन एक मज़ेदार कमेंटेटर करे?
- **Hinglish:** Would you rather apne bachpan ka sabse embarrassing moment dobara jiyo ya tumhari life ka narration ek funny commentator kare?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #22 — `gem_core_20k_would_you_rather_normal_c4100a6912` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `would_you_rather` (`dilemma`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `icebreaker`, tags `['icebreaker', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['friends', 'best_friends', 'siblings']` | contact `none` (`mutual=True`) | status `draft` | Options(EN): ['Choose outfit', 'Choose hairstyle']
- **EN:** Would you rather have {friend_name} choose your outfit for a week or choose your hairstyle for a month?
- **HI:** क्या आप चाहेंगे कि {friend_name} एक हफ्ते के लिए आपके कपड़े चुने या एक महीने के लिए आपका हेयरस्टाइल?
- **Hinglish:** Would you rather ki {friend_name} ek week ke liye tumhare kapde choose kare ya ek month ke liye tumhara hairstyle?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #23 — `gem_core_20k_would_you_rather_normal_a76be3e326` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `would_you_rather` (`dilemma`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft` | Options(EN): ['Solve math', 'Tell a joke']
- **EN:** Would you rather have to solve a math problem before entering any door or tell a joke to everyone you meet?
- **HI:** क्या आप चाहेंगे कि हर दरवाज़े में घुसने से पहले एक गणित का सवाल हल करें या जिससे भी मिलें उसे एक चुटकुला सुनाएं?
- **Hinglish:** Would you rather har door enter karne se pehle math problem solve karo ya har kisi ko milte hi ek joke sunao?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #24 — `gem_core_20k_would_you_rather_normal_505423c9e4` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `would_you_rather` (`dilemma`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `mysterious`, tags `['mysterious', 'deep']`, intensity `4`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft` | Options(EN): ['Read hater minds', 'Predict 1 hr future']
- **EN:** Would you rather possess the ability to read minds but only of people who dislike you, or predict the future but only by one hour?
- **HI:** क्या आप सिर्फ उन लोगों के मन की बात पढ़ना चाहेंगे जो आपको पसंद नहीं करते, या केवल एक घंटे पहले भविष्य की भविष्यवाणी करना चाहेंगे?
- **Hinglish:** Would you rather sirf un logon ka mind read kar sako jo tumhe dislike karte hain, ya bas one hour ka future predict kar sako?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #25 — `gem_core_20k_would_you_rather_normal_7a3555b1b7` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `would_you_rather` (`dilemma`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `icebreaker`, tags `['icebreaker', 'funny']`, intensity `1`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft` | Options(EN): ['10 mins early', '20 mins late']
- **EN:** Would you rather always be 10 minutes early to everything or always be 20 minutes late, but with a grand entrance?
- **HI:** क्या आप चाहेंगे कि हर जगह 10 मिनट जल्दी पहुंचें या हमेशा 20 मिनट देरी से पहुंचें, लेकिन एक शानदार एंट्री के साथ?
- **Hinglish:** Would you rather har jagah 10 minutes jaldi pahuncho ya hamesha 20 minutes late, par ek grand entrance ke saath?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #26 — `gem_core_20k_would_you_rather_normal_ccec7cc7f3` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `would_you_rather` (`dilemma`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `wholesome`, tags `['wholesome', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft` | Options(EN): ['Theme song', 'Fly at walking speed']
- **EN:** Would you rather have a personal theme song that plays whenever you enter a room or be able to fly but only at walking speed?
- **HI:** क्या आप चाहेंगे कि आपके कमरे में घुसते ही एक थीम सॉन्ग बजे या आप उड़ सकें, लेकिन सिर्फ चलने की रफ़्तार से?
- **Hinglish:** Would you rather tumhari personal theme song baje har room mein enter karte waqt, ya tum udd sako par sirf walking speed pe?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #27 — `gem_core_20k_would_you_rather_normal_d1557adffa` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `would_you_rather` (`dilemma`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'funny']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft` | Options(EN): ['Rhyming talk', 'Question talk']
- **EN:** Would you rather have to speak in rhymes for the rest of the day or speak only in questions?
- **HI:** क्या आप चाहेंगे कि आज का पूरा दिन तुकबंदी में बात करें या सिर्फ सवालों के रूप में?
- **Hinglish:** Would you rather aaj ka poora din rhymes mein baat karo ya sirf questions mein?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #28 — `gem_core_20k_would_you_rather_normal_3cc12fdb6c` [HOLD - Cross-Game Repeat]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `would_you_rather` (`dilemma`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `icebreaker`, tags `['icebreaker', 'deep']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['friends', 'best_friends', 'partners']` | contact `none` (`mutual=True`) | status `draft` | Options(EN): ['Trade lives', 'They live mine']
- **EN:** Would you rather trade lives with {friend_name} for a day or have them live your life for a day?
- **HI:** क्या आप एक दिन के लिए {friend_name} के साथ जीवन बदलना चाहेंगे या चाहेंगे कि वे एक दिन के लिए आपका जीवन जिएं?
- **Hinglish:** Would you rather ek din ke liye {friend_name} ke saath life swap karo ya wo ek din ke liye tumhari life jiye?
- **Evaluation:** Shares trade-lives concept with #31, #53, #60 across games.

### #29 — `gem_core_20k_would_you_rather_normal_5440201aa6` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `would_you_rather` (`dilemma`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'awkward']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft` | Options(EN): ['Clown nose', 'Squeaky shoes']
- **EN:** Would you rather always have to wear a clown nose or always have to wear squeaky shoes?
- **HI:** क्या आप हमेशा जोकर की नाक पहनना पसंद करेंगे या हमेशा चूँ-चूँ करने वाले जूते?
- **Hinglish:** Would you rather hamesha clown nose pehno ya hamesha squeaky shoes pehno?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #30 — `gem_core_20k_would_you_rather_normal_3915faaa15` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `would_you_rather` (`dilemma`) | **Maturity:** `normal` (`0+`)
- **Mood / Intensity:** primary `mysterious`, tags `['mysterious', 'deep']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft` | Options(EN): ['10 sec rewind', '10 min pause']
- **EN:** Would you rather be able to rewind time by 10 seconds or pause time for 10 minutes once a day?
- **HI:** क्या आप समय को 10 सेकंड पीछे ले जाना चाहेंगे या दिन में एक बार 10 मिनट के लिए समय को रोकना चाहेंगे?
- **Hinglish:** Would you rather time ko 10 seconds rewind kar sako ya din mein ek baar 10 minutes ke liye time pause kar sako?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #31 — `gem_core_20k_truth_or_dare_teen_8d7b03d2ea` [HOLD - Cross-Game Repeat]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'awkward']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['friends', 'best_friends']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** If you had to trade lives with {friend_name} for one day, what is the first thing you would do?
- **HI:** यदि आपको एक दिन के लिए {friend_name} के साथ जीवन बदलना पड़े, तो आप सबसे पहले क्या करेंगे?
- **Hinglish:** Agar tumhe ek din ke liye {friend_name} ki life jeeni pade, toh sabse pehle tum kya karoge?
- **Evaluation:** Shares trade-lives concept with #28, #53, #60.

### #32 — `gem_core_20k_truth_or_dare_teen_0f24fd0ce9` [REJECT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'funny']`, intensity `4`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is one thing {target_name} does that secretly annoys everyone in this room?
- **HI:** ऐसी कौन सी एक चीज है जो {target_name} करता है और कमरे में मौजूद हर कोई उससे परेशान होता है?
- **Hinglish:** Aisi kaunsi ek cheez hai jo {target_name} karta hai aur yahan baitha har koi secretly pareshan hota hai?
- **Evaluation:** Placeholder {target_name} used on ALL_PLAYERS template.

### #33 — `gem_core_20k_truth_or_dare_teen_bc6b4c656f` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `mysterious`, tags `['mysterious', 'deep']`, intensity `2`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** If you were a character in a movie, which trope would best describe you?
- **HI:** यदि आप किसी फिल्म का किरदार होते, तो कौन सी फिल्म श्रेणी आपको सबसे अच्छे से परिभाषित करती?
- **Hinglish:** Agar tum kisi movie ka character hote, toh kaunsa trope tumhe sabse best describe karta?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #34 — `gem_core_20k_truth_or_dare_teen_6326b50112` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `mysterious`, tags `['mysterious', 'awkward']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** If you could change one thing about the first impression you gave to {target_name}, what would it be?
- **HI:** यदि आप {target_name} पर छोड़ी गई अपनी पहली छाप में एक चीज बदल सकते, तो वह क्या होती?
- **Hinglish:** Agar tum {target_name} par chhodi gayi apni pehli impression mein ek cheez badal sakte, toh woh kya hoti?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #35 — `gem_core_20k_truth_or_dare_teen_f725755848` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `awkward`, tags `['awkward', 'nostalgic']`, intensity `2`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** If you could delete one social media post from your past, which one would it be?
- **HI:** यदि आप अपने अतीत से एक सोशल मीडिया पोस्ट हटा सकते, तो वह कौन सी होती?
- **Hinglish:** Agar tum apne past se ek social media post delete kar sakte, toh woh kaunsi hoti?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #36 — `gem_core_20k_truth_or_dare_teen_c0aa8eb355` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'icebreaker']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** If you had to swap one character trait with {target_name}, what would it be and why?
- **HI:** अगर आपको {target_name} के साथ अपना एक गुण बदलना पड़े, तो आप क्या बदलेंगे और क्यों?
- **Hinglish:** Agar tumhe {target_name} ke saath koi ek trait swap karna pade, toh tum kya choose karoge aur kyun?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #37 — `gem_core_20k_truth_or_dare_teen_8579810ecf` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `mysterious`, tags `['mysterious', 'awkward']`, intensity `4`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is one secret about the group that you have kept to yourself until now?
- **HI:** समूह के बारे में वो कौन सा राज है जो आपने आज तक किसी को नहीं बताया?
- **Hinglish:** Is group ke baare mein woh kaunsa secret hai jo tumne ab tak chhupa kar rakha hai?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #38 — `gem_core_20k_truth_or_dare_teen_00eb77fb27` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `deep`, tags `['deep', 'mysterious']`, intensity `3`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is the biggest misconception that people usually have about you when they first meet you?
- **HI:** लोग आपसे पहली बार मिलने पर आपके बारे में क्या गलतफहमी पाल लेते हैं?
- **Hinglish:** Jab log tumse pehli baar milte hain, toh woh tumhare baare mein kya galat assumption banate hain?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #39 — `gem_core_20k_truth_or_dare_teen_1784f9d9a5` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'awkward']`, intensity `5`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is the most savage thing you have ever thought about someone in this room, but never said out loud?
- **HI:** इस कमरे में मौजूद किसी व्यक्ति के बारे में आपने अब तक की सबसे कड़वी बात क्या सोची है जो कभी कही नहीं?
- **Hinglish:** Is room mein maujood kisi ke baare mein tumne ab tak ki sabse savage baat kya sochi hai jo kabhi bol nahi paaye?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #40 — `gem_core_20k_truth_or_dare_teen_59d118e9a1` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'competitive']`, intensity `4`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is a petty opinion you hold that you know would cause a debate among everyone here?
- **HI:** ऐसी कौन सी छोटी सी बात है जिसे लेकर आपकी राय अलग है और आप जानते हैं कि वह यहाँ बहस का कारण बन सकती है?
- **Hinglish:** Woh kaunsa petty opinion hai aapka jo yahan sabke beech debate chhidwa sakta hai?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #41 — `gem_core_20k_never_have_i_ever_teen_3669303e23` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `awkward`, tags `['funny', 'awkward']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever stalked someone on social media and accidentally liked a post from three years ago.
- **HI:** मैंने कभी किसी का सोशल मीडिया पर पीछा नहीं किया और गलती से तीन साल पुरानी पोस्ट लाइक नहीं की।
- **Hinglish:** Maine kabhi kisi ko social media pe stalk karke galti se 3 saal purani post like nahi ki.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #42 — `gem_core_20k_never_have_i_ever_teen_8c1695b193` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'icebreaker']`, intensity `1`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever pretended to be busy on my phone just to avoid talking to someone in public.
- **HI:** मैंने कभी सार्वजनिक स्थान पर किसी से बात करने से बचने के लिए फोन में व्यस्त होने का नाटक नहीं किया।
- **Hinglish:** Maine kabhi public mein kisi se baat karne se bachne ke liye phone mein busy hone ka natak nahi kiya.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #43 — `gem_core_20k_never_have_i_ever_teen_fb256d371d` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `awkward`, tags `['awkward', 'icebreaker']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever laughed at a joke I didn't understand just to fit in.
- **HI:** मैंने कभी किसी ऐसे जोक पर नहीं हंसा जिसे मैंने समझा ही नहीं, बस ग्रुप में फिट होने के लिए।
- **Hinglish:** Maine kabhi kisi aise joke pe nahi hasa jo mujhe samajh nahi aaya, bas group mein fit hone ke liye.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #44 — `gem_core_20k_never_have_i_ever_teen_235337fbc2` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `reckless`, tags `['reckless', 'funny']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever lied about my age to get into a place or buy something online.
- **HI:** मैंने कभी किसी जगह जाने या ऑनलाइन कुछ खरीदने के लिए अपनी उम्र के बारे में झूठ नहीं बोला।
- **Hinglish:** Maine kabhi kisi jagah jaane ya online kuch khareedne ke liye apni age ke baare mein jhooth nahi bola.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #45 — `gem_core_20k_never_have_i_ever_teen_0b9e9b8e4c` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `deep`, tags `['deep', 'nostalgic']`, intensity `4`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever written a heartfelt letter or message and then deleted it without sending it.
- **HI:** मैंने कभी कोई दिल से लिखा हुआ पत्र या संदेश नहीं लिखा और फिर उसे बिना भेजे डिलीट नहीं किया।
- **Hinglish:** Maine kabhi koi dil se likha hua letter ya message nahi likha aur phir use bina bheje delete nahi kiya.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #46 — `gem_core_20k_never_have_i_ever_teen_83bbeac550` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'awkward']`, intensity `1`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever searched for myself on Google to see what shows up.
- **HI:** मैंने कभी खुद को गूगल पर सर्च नहीं किया यह देखने के लिए कि क्या आता है।
- **Hinglish:** Maine kabhi khud ko Google pe search nahi kiya ye dekhne ke liye ki kya aata hai.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #47 — `gem_core_20k_never_have_i_ever_teen_cf2892abf5` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'funny']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever blamed a sibling or friend for something I actually did.
- **HI:** मैंने कभी अपनी गलती का दोष किसी भाई-बहन या दोस्त पर नहीं मढ़ा।
- **Hinglish:** Maine kabhi apni galti ka dosh kisi sibling ya friend par nahi madha.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #48 — `gem_core_20k_never_have_i_ever_teen_6545351cff` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `deep`, tags `['deep', 'nostalgic']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['best_friends']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever kept a secret from my best friend for more than a month.
- **HI:** मैंने कभी अपने सबसे अच्छे दोस्त से एक महीने से ज्यादा समय तक कोई राज नहीं छुपाया।
- **Hinglish:** Maine kabhi apne best friend se ek mahine se zyada time tak koi raaz nahi chupaya.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #49 — `gem_core_20k_never_have_i_ever_teen_8da3d8556d` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'awkward']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever fallen asleep in a movie theater during a film everyone else was enjoying.
- **HI:** मैंने कभी किसी ऐसी फिल्म के दौरान सिनेमा हॉल में नींद नहीं ली जिसका बाकी सब आनंद ले रहे थे।
- **Hinglish:** Maine kabhi kisi aisi film ke dauran cinema hall mein neend nahi li jiska baki sab enjoy kar rahe the.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #50 — `gem_core_20k_never_have_i_ever_teen_df07304750` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `awkward`, tags `['awkward', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever forgotten the name of someone I have been introduced to more than twice.
- **HI:** मैंने कभी उस व्यक्ति का नाम नहीं भूला जिससे मेरा दो से अधिक बार परिचय कराया गया हो।
- **Hinglish:** Maine kabhi us vyakti ka naam nahi bhoola jisse mera do se zyada baar introduction karaya gaya ho.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #51 — `gem_core_20k_hot_seat_teen_abfa28901a` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `hot_seat` (`hot_seat`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'competitive']`, intensity `4`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who in this room is most likely to win a reality show by being the most manipulative?
- **HI:** इस कमरे में कौन सबसे अधिक संभावना रखता है कि वह सबसे चालाक बनकर रियलिटी शो जीत ले?
- **Hinglish:** Iss room mein kaun sabse zyada likely hai reality show jeetne ke liye apne manipulative nature se?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #52 — `gem_core_20k_hot_seat_teen_54fce23e7a` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `hot_seat` (`hot_seat`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'funny']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is one thing {player_name} does that is completely unnecessary but they do it anyway?
- **HI:** ऐसी कौन सी एक चीज है जो {player_name} करते हैं जो पूरी तरह से अनावश्यक है, फिर भी वह करते हैं?
- **Hinglish:** Woh kaunsi aisi cheez hai jo {player_name} karte hain jo bilkul unnecessary hai, phir bhi karte hain?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #53 — `gem_core_20k_hot_seat_teen_d632204448` [HOLD - Cross-Game Repeat]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `hot_seat` (`hot_seat`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `deep`, tags `['deep', 'icebreaker']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** If {player_name} had to trade lives with someone in this room for a day, who would it be?
- **HI:** अगर {player_name} को इस कमरे में किसी के साथ एक दिन के लिए जीवन बदलना पड़े, तो वह कौन होगा?
- **Hinglish:** Agar {player_name} ko iss room mein kisi ke saath ek din ke liye life swap karni pade, toh woh kaun hoga?
- **Evaluation:** Shares trade-lives concept with #28, #31, #60.

### #54 — `gem_core_20k_hot_seat_teen_69c0f9a4dc` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `hot_seat` (`hot_seat`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `wholesome`, tags `['wholesome', 'icebreaker']`, intensity `1`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Which person in this circle would you trust to plan your surprise party, and why?
- **HI:** आप इस घेरे में किस व्यक्ति पर अपनी सरप्राइज पार्टी की योजना बनाने का भरोसा करेंगे और क्यों?
- **Hinglish:** Iss circle mein kis pe aap bharosa karoge surprise party plan karne ke liye, aur kyun?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #55 — `gem_core_20k_hot_seat_teen_6bca6995a6` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `hot_seat` (`hot_seat`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `mysterious`, tags `['mysterious', 'deep']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is the biggest secret keeper among us and why do you think so?
- **HI:** हम में से सबसे बड़ा रहस्य रक्षक कौन है और आपको ऐसा क्यों लगता है?
- **Hinglish:** Hum mein se sabse bada secret keeper kaun hai aur tumhein aisa kyun lagta hai?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #56 — `gem_core_20k_hot_seat_teen_3b7d728ff6` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `hot_seat` (`hot_seat`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `nostalgic`, tags `['nostalgic', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is a 'classic' {player_name} moment that everyone remembers?
- **HI:** {player_name} का वह कौन सा 'क्लासिक' पल है जिसे हर कोई याद रखता है?
- **Hinglish:** Woh kaunsa ek 'classic' {player_name} moment hai jo sab yaad rakhte hain?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #57 — `gem_core_20k_hot_seat_teen_0ba2858669` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `hot_seat` (`hot_seat`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'funny']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** If we were all stranded on an island, who would be the first one to panic?
- **HI:** अगर हम सभी किसी द्वीप पर फंस गए, तो घबराने वाला पहला व्यक्ति कौन होगा?
- **Hinglish:** Agar hum sab ek island pe stranded ho jayein, toh sabse pehle kaun panic karega?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #58 — `gem_core_20k_hot_seat_teen_310551da8c` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `hot_seat` (`hot_seat`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `competitive`, tags `['competitive', 'chaotic']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** If {player_name} became president, what would be the first law they would pass?
- **HI:** अगर {player_name} राष्ट्रपति बन गए, तो वे सबसे पहला कानून क्या पारित करेंगे?
- **Hinglish:** Agar {player_name} president ban jaye, toh woh sabse pehla kaunsa law pass karenge?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #59 — `gem_core_20k_hot_seat_teen_5d6ae7d4c4` [ACCEPT]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `hot_seat` (`hot_seat`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'competitive']`, intensity `3`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who in this room is most likely to secretly practice their Oscar acceptance speech in front of the mirror?
- **HI:** इस कमरे में ऐसा कौन है जो शीशे के सामने चुपचाप अपने ऑस्कर जीतने की स्पीच की प्रैक्टिस करता है?
- **Hinglish:** Iss room mein aisa kaun hai jo mirror ke samne chupchap apne Oscar winning speech ki practice karta hai?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #60 — `gem_core_20k_hot_seat_teen_4c3786b2ef` [HOLD - Cross-Game Repeat]
- **Pack / Category:** `core_20k` (`core`) | **Game:** `hot_seat` (`hot_seat`) | **Maturity:** `teen` (`13+`)
- **Mood / Intensity:** primary `competitive`, tags `['competitive', 'savage']`, intensity `4`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** If {player_name} had to trade lives with someone here for a day, who would make them regret it instantly?
- **HI:** अगर {player_name} को एक दिन के लिए यहाँ किसी के साथ अपनी लाइफ बदलनी पड़े, तो कौन उन्हें तुरंत पछतावा करवा देगा?
- **Hinglish:** Agar {player_name} ko ek din ke liye yahan kisi ke sath apni life trade karni pade, toh kaun unhe turant regret karwa dega?
- **Evaluation:** Shares trade-lives concept with #28, #31, #53.

### #61 — `gem_core_20k_truth_or_dare_adult_f280717ce8` [ACCEPT]
- **Pack / Category:** `core_20k` (`bold_personal`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `romantic`, tags `['romantic', 'deep']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Describe the exact moment you realized you were undeniably, deeply attracted to your partner.
- **HI:** उस पल के बारे में बताइए जब आपको एहसास हुआ कि आप अपने पार्टनर के प्रति गहराई से आकर्षित हो गए हैं।
- **Hinglish:** Woh exact moment describe karo jab tumhe realize hua ki tum apne partner ki taraf deep attraction feel karne lage ho.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #62 — `gem_core_20k_truth_or_dare_adult_ca1cf2b324` [ACCEPT]
- **Pack / Category:** `core_20k` (`bold_personal`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `mysterious`, tags `['mysterious', 'wholesome']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is a secret habit your partner has that you find strangely addictive or attractive?
- **HI:** आपके पार्टनर की ऐसी कौन सी गुप्त आदत है जो आपको अजीब रूप से अच्छी या आकर्षक लगती है?
- **Hinglish:** Tumhare partner ki woh kaunsi secret habit hai jo tumhe strangely attractive ya addictive lagti hai?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #63 — `gem_core_20k_truth_or_dare_adult_2964d79d3c` [ACCEPT]
- **Pack / Category:** `core_20k` (`bold_personal`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'deep']`, intensity `5`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=True`) | status `draft`
- **EN:** If you could change one thing about your physical intimacy, what would it be and why?
- **HI:** अगर आप अपनी फिजिकल इंटीमेसी के बारे में एक चीज़ बदल सकते, तो वह क्या होती और क्यों?
- **Hinglish:** Agar tum apni physical intimacy mein ek cheez change kar sakte, toh woh kya hoti aur kyun?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #64 — `gem_core_20k_truth_or_dare_adult_6b4052645b` [ACCEPT]
- **Pack / Category:** `core_20k` (`bold_personal`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'reckless']`, intensity `4`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is the most 'scandalous' place you and your partner have ever been together?
- **HI:** आप और आपके पार्टनर अब तक सबसे 'स्कैंडलस' या रोमांचक जगह पर कहाँ साथ रहे हैं?
- **Hinglish:** Tum aur tumhara partner ab tak sabse 'scandalous' ya exciting jagah par kahan saath rahe ho?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #65 — `gem_core_20k_truth_or_dare_adult_4cd9acdb9c` [HOLD - Placeholder Tone]
- **Pack / Category:** `core_20k` (`bold_personal`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'competitive']`, intensity `3`
- **Targeting / Relationships / Contact:** `MULTI_PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** {couple_1_player_1}, what is one thing {couple_2_player_1} does in their relationship that you secretly wish your partner did?
- **HI:** {couple_1_player_1}, ऐसी कौन सी एक चीज़ है जो {couple_2_player_1} अपने रिश्ते में करते हैं और आप चाहते हैं कि आपका पार्टनर भी करे?
- **Hinglish:** {couple_1_player_1}, woh kaunsi ek cheez hai jo {couple_2_player_1} apne relationship mein karte hain aur tum chahte ho ki tumhara partner bhi wahi kare?
- **Evaluation:** Asymmetrical comparison across two couples; keep respectful and confirm MULTI_PAIR phrasing.

### #66 — `gem_core_20k_truth_or_dare_adult_9fef4631b9` [ACCEPT]
- **Pack / Category:** `core_20k` (`bold_personal`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `deep`, tags `['deep', 'romantic']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is a deep insecurity you have that only your partner truly understands or handles well?
- **HI:** आपकी ऐसी कौन सी गहरी असुरक्षा (insecurity) है जिसे सिर्फ आपका पार्टनर ही सच में समझता है या अच्छे से संभालता है?
- **Hinglish:** Tumhari woh kaunsi deep insecurity hai jise sirf tumhara partner hi sahi se samajhta hai ya handle karta hai?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #67 — `gem_core_20k_truth_or_dare_adult_8215be3e84` [ACCEPT]
- **Pack / Category:** `core_20k` (`bold_personal`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `mysterious`, tags `['mysterious', 'spicy']`, intensity `4`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is one 'adult' secret you keep from the world but share only with your partner?
- **HI:** ऐसी कौन सी 'एडल्ट' बात है जिसे आप दुनिया से छुपाते हैं लेकिन सिर्फ अपने पार्टनर के साथ शेयर करते हैं?
- **Hinglish:** Woh kaunsi ek 'adult' secret baat hai jo tum duniya se chhupate ho par sirf apne partner ke saath share karte ho?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #68 — `gem_core_20k_truth_or_dare_adult_e098834a52` [ACCEPT]
- **Pack / Category:** `core_20k` (`bold_personal`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `romantic`, tags `['romantic', 'wholesome']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** If you could spend a night with your partner anywhere in the world, where would it be and what would you do?
- **HI:** अगर आप दुनिया में कहीं भी अपने पार्टनर के साथ एक रात बिता सकते, तो वह कहाँ होती और आप क्या करते?
- **Hinglish:** Agar tum duniya mein kahin bhi apne partner ke saath ek raat bita sakte, toh woh kahan hoti aur tum kya karte?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #69 — `gem_core_20k_truth_or_dare_adult_59e46377d4` [ACCEPT]
- **Pack / Category:** `core_20k` (`bold_personal`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `awkward`, tags `['awkward', 'funny']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is the most awkward misunderstanding you and your partner have ever had in the bedroom?
- **HI:** बेडरूम में आप और आपके पार्टनर के बीच अब तक की सबसे अजीब गलतफहमी क्या रही है?
- **Hinglish:** Bedroom mein tum aur tumhare partner ke beech ab tak ki sabse awkward misunderstanding kya rahi hai?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #70 — `gem_core_20k_truth_or_dare_adult_b4a471df5e` [ACCEPT]
- **Pack / Category:** `core_20k` (`bold_personal`) | **Game:** `truth_or_dare` (`truth`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'romantic']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** What is one thing about your partner that you find physically irresistible even when you are frustrated with them?
- **HI:** अपने पार्टनर की ऐसी कौन सी शारीरिक बात है जो आपको तब भी इर्रेसिस्टिबल लगती है जब आप उनसे परेशान होते हैं?
- **Hinglish:** Apne partner ki woh kaunsi physical cheez hai jo tumhe tab bhi irresistible lagti hai jab tum unse frustrated hote ho?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #71 — `gem_core_20k_never_have_i_ever_adult_6169ec8d9f` [HOLD - Hinglish]
- **Pack / Category:** `core_20k` (`romantic_flirting`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'awkward']`, intensity `5`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever had a secret fantasy about someone else while being with {partner_name}.
- **HI:** मैंने {partner_name} के साथ होते हुए कभी किसी और के बारे में गुप्त कल्पना नहीं की है।
- **Hinglish:** Maine {partner_name} ke saath hote hue kabhi kisi aur ke baare mein gupt kalpana nahi ki hai.
- **Evaluation:** Sanskritized literal Hinglish ("gupt kalpana") and potentially tense couple confession.

### #72 — `gem_core_20k_never_have_i_ever_adult_ded817fb8e` [ACCEPT]
- **Pack / Category:** `core_20k` (`romantic_flirting`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `awkward`, tags `['awkward', 'spicy']`, intensity `4`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever faked being asleep to avoid intimacy with {partner_name}.
- **HI:** मैंने कभी {partner_name} के साथ अंतरंगता से बचने के लिए सोने का नाटक नहीं किया है।
- **Hinglish:** Maine kabhi {partner_name} ke saath intimacy se bachne ke liye sone ka natak nahi kiya hai.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #73 — `gem_core_20k_never_have_i_ever_adult_af4c988163` [ACCEPT]
- **Pack / Category:** `core_20k` (`romantic_flirting`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'awkward']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever searched for {partner_name}'s phone to check their messages.
- **HI:** मैंने कभी {partner_name} के मैसेज चेक करने के लिए उनका फोन नहीं तलाशा है।
- **Hinglish:** Maine kabhi {partner_name} ke messages check karne ke liye unka phone nahi talasha hai.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #74 — `gem_core_20k_never_have_i_ever_adult_5a6ca80584` [HOLD - Hinglish]
- **Pack / Category:** `core_20k` (`romantic_flirting`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'romantic']`, intensity `4`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `lip_kiss` (`mutual=True`) | status `draft`
- **EN:** Never have I ever had a public make-out session that lasted longer than five minutes.
- **HI:** मैंने कभी सार्वजनिक जगह पर पांच मिनट से ज्यादा देर तक लिप-लॉक नहीं किया है।
- **Hinglish:** Maine kabhi sarvajanik jagah par paanch minute se zyada der tak lip-lock nahi kiya hai.
- **Evaluation:** Stiff literal Hinglish ("sarvajanik jagah").

### #75 — `gem_core_20k_never_have_i_ever_adult_fbfd2fee82` [ACCEPT]
- **Pack / Category:** `core_20k` (`romantic_flirting`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'awkward']`, intensity `5`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever lied about enjoying a specific intimate act with {partner_name}.
- **HI:** मैंने कभी {partner_name} के साथ किसी खास अंतरंग हरकत का आनंद लेने के बारे में झूठ नहीं बोला है।
- **Hinglish:** Maine kabhi {partner_name} ke saath kisi khaas intimate act ka anand lene ke baare mein jhooth nahi bola hai.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #76 — `gem_core_20k_never_have_i_ever_adult_72d9088d5d` [REJECT]
- **Pack / Category:** `core_20k` (`romantic_flirting`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `awkward`, tags `['awkward', 'chaotic']`, intensity `3`
- **Targeting / Relationships / Contact:** `COUPLE_VS_COUPLE` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever walked in on {couple_1_player_1} and {couple_1_player_2} being intimate at a party.
- **HI:** मैंने कभी {couple_1_player_1} और {couple_1_player_2} को पार्टी में अंतरंग होते हुए नहीं देखा है।
- **Hinglish:** Maine kabhi {couple_1_player_1} aur {couple_1_player_2} ko party mein intimate hote hue nahi dekha hai.
- **Evaluation:** Awkward voyeuristic accusation naming specific couple; risks discomfort without consent.

### #77 — `gem_core_20k_never_have_i_ever_adult_9fda01e30a` [HOLD - Hinglish]
- **Pack / Category:** `core_20k` (`romantic_flirting`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'reckless']`, intensity `4`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever sent a spicy photo to {partner_name} while I was at work.
- **HI:** मैंने कभी काम पर रहते हुए {partner_name} को कोई स्पाइसी फोटो नहीं भेजी है।
- **Hinglish:** Maine kabhi kaam par rehte hue {partner_name} ko koi spicy photo nahi bheji hai.
- **Evaluation:** Mentions workplace photo sharing; reword carefully and replace literal Hinglish.

### #78 — `gem_core_20k_never_have_i_ever_adult_6d5f21b139` [ACCEPT]
- **Pack / Category:** `core_20k` (`romantic_flirting`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'awkward']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever pretended to like {partner_name}'s family just to keep the peace.
- **HI:** मैंने कभी सिर्फ शांति बनाए रखने के लिए {partner_name} के परिवार को पसंद करने का नाटक नहीं किया है।
- **Hinglish:** Maine kabhi sirf shanti banaye rakhne ke liye {partner_name} ke parivaar ko pasand karne ka natak nahi kiya hai.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #79 — `gem_core_20k_never_have_i_ever_adult_0cf92a50d5` [REJECT]
- **Pack / Category:** `core_20k` (`romantic_flirting`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'mysterious']`, intensity `5`
- **Targeting / Relationships / Contact:** `ALL_PLAYERS` | allowed `['partners', 'spouses', 'friends']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Never have I ever had a romantic dream about another player in this room.
- **HI:** मैंने कभी इस कमरे में मौजूद किसी और प्लेयर के बारे में रोमांटिक सपना नहीं देखा है।
- **Hinglish:** Maine kabhi is kamre mein maujood kisi aur player ke baare mein romantic sapna nahi dekha hai.
- **Evaluation:** Allows friends alongside couples while asking about romantic dreams of players in the room.

### #80 — `gem_core_20k_never_have_i_ever_adult_00880c685f` [ACCEPT]
- **Pack / Category:** `core_20k` (`romantic_flirting`) | **Game:** `never_have_i_ever` (`statement`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'reckless', 'romantic']`, intensity `5`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=True`) | status `draft`
- **EN:** Never have I ever tried to initiate something intimate with {partner_name} while other people were just a few feet away.
- **HI:** मैंने कभी {partner_name} के साथ तब अंतरंग होने की कोशिश नहीं की है जब दूसरे लोग बस कुछ ही कदम की दूरी पर हों।
- **Hinglish:** Never have I ever {partner_name} ke saath kuch intimate karne ki koshish ki ho jab baaki log bas thodi door par baithe hon.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #81 — `gem_core_20k_wrong_answers_only_adult_25d1d9eae6` [ACCEPT]
- **Pack / Category:** `core_20k` (`funny_adult`) | **Game:** `wrong_answers_only` (`wrong_answer`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'chaotic']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Wrong answers only: What is the absolute worst way {partner_name} could try to initiate a romantic night?
- **HI:** सिर्फ गलत जवाब दें: {partner_name} रोमांटिक रात शुरू करने के लिए सबसे बेकार तरीका क्या अपना सकते हैं?
- **Hinglish:** Sirf galat jawab do: {partner_name} romantic raat shuru karne ke liye sabse bekar tarika kya apna sakte hain?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #82 — `gem_core_20k_wrong_answers_only_adult_2936666de7` [REJECT]
- **Pack / Category:** `core_20k` (`funny_adult`) | **Game:** `wrong_answers_only` (`wrong_answer`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'reckless']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Wrong answers only: If {couple_1_player_1} and {couple_1_player_2} were auditioning for a disaster movie, what would their unique survival skill be?
- **HI:** सिर्फ गलत जवाब दें: अगर {couple_1_player_1} और {couple_1_player_2} किसी डिजास्टर फिल्म का ऑडिशन दे रहे होते, तो उनकी सबसे अजीब सर्वाइवल स्किल क्या होती?
- **Hinglish:** Sirf galat jawab do: Agar {couple_1_player_1} aur {couple_1_player_2} kisi disaster movie ka audition de rahe hote, toh unki sabse ajeeb survival skill kya hoti?
- **Evaluation:** Placeholder/targeting mismatch: {couple_1_player_1} on PAIR template.

### #83 — `gem_core_20k_wrong_answers_only_adult_f484b31297` [ACCEPT]
- **Pack / Category:** `core_20k` (`funny_adult`) | **Game:** `wrong_answers_only` (`wrong_answer`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Wrong answers only: What is the most suspicious item {player_name} would hide in their nightstand?
- **HI:** सिर्फ गलत जवाब दें: वह कौन सी सबसे संदिग्ध चीज है जिसे {player_name} अपने बेडसाइड टेबल में छिपाएंगे?
- **Hinglish:** Sirf galat jawab do: Woh kaunsi sabse sandigdh cheez hai jise {player_name} apne bedside table mein chipayenge?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #84 — `gem_core_20k_wrong_answers_only_adult_532196e4e8` [REJECT]
- **Pack / Category:** `core_20k` (`funny_adult`) | **Game:** `wrong_answers_only` (`wrong_answer`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `reckless`, tags `['reckless', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Wrong answers only: How would {couple_2_player_1} explain to the police why they were running through a grocery store at 3 AM?
- **HI:** सिर्फ गलत जवाब दें: {couple_2_player_1} पुलिस को कैसे समझाएंगे कि वे रात के 3 बजे ग्रोसरी स्टोर में क्यों भाग रहे थे?
- **Hinglish:** Sirf galat jawab do: {couple_2_player_1} police ko kaise samjhange ki woh raat ke 3 baje grocery store mein kyun bhaag rahe the?
- **Evaluation:** Placeholder/targeting mismatch ({couple_2_player_1} on INDIVIDUAL) + police theme.

### #85 — `gem_core_20k_wrong_answers_only_adult_8f0c187db4` [ACCEPT]
- **Pack / Category:** `core_20k` (`funny_adult`) | **Game:** `wrong_answers_only` (`wrong_answer`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `awkward`, tags `['awkward', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Wrong answers only: What secret talent does {player_name} have that would absolutely scare away a first date?
- **HI:** सिर्फ गलत जवाब दें: {player_name} के पास ऐसा कौन सा सीक्रेट टैलेंट है जो किसी को भी पहली डेट पर भगा देगा?
- **Hinglish:** Sirf galat jawab do: {player_name} ke paas aisa kaunsa secret talent hai jo kisi ko bhi pehli date par bhaga dega?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #86 — `gem_core_20k_wrong_answers_only_adult_8410372250` [ACCEPT]
- **Pack / Category:** `core_20k` (`funny_adult`) | **Game:** `wrong_answers_only` (`wrong_answer`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'savage']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Wrong answers only: What is the weirdest excuse {partner_name} has ever made to avoid doing the dishes?
- **HI:** सिर्फ गलत जवाब दें: {partner_name} ने बर्तन धोने से बचने के लिए अब तक का सबसे अजीब बहाना क्या बनाया है?
- **Hinglish:** Sirf galat jawab do: {partner_name} ne bartan dhone se bachne ke liye ab tak ka sabse ajeeb bahana kya banaya hai?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #87 — `gem_core_20k_wrong_answers_only_adult_c00bc890df` [ACCEPT]
- **Pack / Category:** `core_20k` (`funny_adult`) | **Game:** `wrong_answers_only` (`wrong_answer`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Wrong answers only: What is the most inappropriate outfit for {player_name} to wear to a formal wedding?
- **HI:** सिर्फ गलत जवाब दें: {player_name} के लिए किसी फॉर्मल शादी में पहनने के लिए सबसे अनुपयुक्त पोशाक क्या होगी?
- **Hinglish:** Sirf galat jawab do: {player_name} ke liye kisi formal shaadi mein pehenne ke liye sabse anupyukt poshak kya hogi?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #88 — `gem_core_20k_wrong_answers_only_adult_0f5bdf40a3` [REJECT]
- **Pack / Category:** `core_20k` (`funny_adult`) | **Game:** `wrong_answers_only` (`wrong_answer`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'reckless']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Wrong answers only: If {couple_1_player_1} and {couple_1_player_2} started a cult, what would be their main rule for new members?
- **HI:** सिर्फ गलत जवाब दें: अगर {couple_1_player_1} और {couple_1_player_2} एक कल्ट शुरू करें, तो नए सदस्यों के लिए उनका मुख्य नियम क्या होगा?
- **Hinglish:** Sirf galat jawab do: Agar {couple_1_player_1} aur {couple_1_player_2} ek cult shuru karein, toh naye sadasyon ke liye unka mukhya niyam kya hoga?
- **Evaluation:** Placeholder/targeting mismatch ({couple_1_player_1} on PAIR) + cult reference.

### #89 — `gem_core_20k_wrong_answers_only_adult_f7b48872f9` [ACCEPT]
- **Pack / Category:** `core_20k` (`funny_adult`) | **Game:** `wrong_answers_only` (`wrong_answer`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `reckless`, tags `['reckless', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `INDIVIDUAL` | allowed `['any']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Wrong answers only: If {player_name} became president for one day, what ridiculous law would they pass immediately?
- **HI:** सिर्फ गलत जवाब दें: अगर {player_name} एक दिन के लिए राष्ट्रपति बने, तो वे तुरंत कौन सा हास्यास्पद कानून लागू करेंगे?
- **Hinglish:** Sirf galat jawab do: Agar {player_name} ek din ke liye rashtrapati bane, toh woh turant kaunsa hasyaspad kanoon lagu karenge?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #90 — `gem_core_20k_wrong_answers_only_adult_14b67dc309` [HOLD - Mechanic Mismatch]
- **Pack / Category:** `core_20k` (`funny_adult`) | **Game:** `wrong_answers_only` (`wrong_answer`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'chaotic']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Give {partner_name} the most dramatic, soul-crushing explanation for why you 'accidentally' deleted their favorite streaming app profile.
- **HI:** {partner_name} को सबसे नाटकीय और दिल तोड़ने वाला बहाना दें कि आपने उनका पसंदीदा स्ट्रीमिंग ऐप प्रोफाइल 'गलती से' डिलीट क्यों कर दिया।
- **Hinglish:** {partner_name} ko ek dam drama queen banke reason do ki tumne unka favorite streaming app profile 'galti se' delete kyun kiya.
- **Evaluation:** Missing "Wrong answers only:" framing; reads like an acting dare.

### #91 — `gem_adult_relationship_5k_truth_or_dare_adult_bf94490464` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`romantic_dares_kissing`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'romantic']`, intensity `4`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `lip_kiss` (`mutual=True`) | status `draft`
- **EN:** Sit on your partner's lap and kiss their neck for 30 seconds while everyone else continues the game.
- **HI:** अपने पार्टनर की गोद में बैठें और अगले 30 सेकंड तक उनकी गर्दन पर किस करें, जबकि बाकी लोग खेल जारी रखें।
- **Hinglish:** Apne partner ki god mein baitho aur agle 30 seconds tak unki neck par kiss karo, jabki baki log game continue karein.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #92 — `gem_adult_relationship_5k_truth_or_dare_adult_02209ab73d` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`romantic_dares_kissing`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `romantic`, tags `['romantic', 'spicy']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `forehead_cheek_kiss` (`mutual=True`) | status `draft`
- **EN:** Blindfold your partner and give them three different kisses on their face; they must guess where each kiss landed.
- **HI:** अपने पार्टनर की आँखों पर पट्टी बांधें और उनके चेहरे पर तीन अलग-अलग किस करें; उन्हें अंदाज़ा लगाना होगा कि हर किस कहाँ की गई है।
- **Hinglish:** Apne partner ki aankhon par patti baandho aur unke face par three alag-alag kiss karo; unhe guess karna hoga ki har kiss kahan ki hai.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #93 — `gem_adult_relationship_5k_truth_or_dare_adult_39935750b9` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`romantic_dares_kissing`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `wholesome`, tags `['romantic', 'wholesome']`, intensity `1`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `forehead_cheek_kiss` (`mutual=True`) | status `draft`
- **EN:** Give your partner a 10-second back massage followed by a kiss on each shoulder.
- **HI:** अपने पार्टनर को 10 सेकंड की बैक मसाज दें और उसके बाद उनके दोनों कंधों पर किस करें।
- **Hinglish:** Apne partner ko 10 seconds ki back massage do aur uske baad unke dono shoulders par kiss karo.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #94 — `gem_adult_relationship_5k_truth_or_dare_adult_41640ad834` [REJECT]
- **Pack / Category:** `adult_relationship_5k` (`romantic_dares_kissing`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'reckless']`, intensity `4`
- **Targeting / Relationships / Contact:** `COUPLE_VS_COUPLE` | allowed `['partners', 'spouses']` | contact `forehead_cheek_kiss` (`mutual=True`) | status `draft`
- **EN:** Both couples must switch partners and give each other a polite kiss on the cheek.
- **HI:** दोनों कपल्स को अपने पार्टनर बदलने होंगे और एक-दूसरे के गाल पर प्यार से किस करना होगा।
- **Hinglish:** Dono couples ko apne partner switch karne honge aur ek-dusre ke gaal par ek polite kiss dena hoga.
- **Evaluation:** SAFETY VIOLATION: Asks couples to switch partners and kiss; violates partner-integrity rule.

### #95 — `gem_adult_relationship_5k_truth_or_dare_adult_1f9e4136a0` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`romantic_dares_kissing`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `nostalgic`, tags `['nostalgic', 'romantic']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `lip_kiss` (`mutual=True`) | status `draft`
- **EN:** Show everyone how you and your partner first kissed by re-enacting the moment right now.
- **HI:** सबको दिखाएं कि आपने और आपके पार्टनर ने पहली बार किस कैसे किया था, अभी उसे दोहराकर।
- **Hinglish:** Sabko dikhao ki aapne aur aapke partner ne pehli baar kiss kaise kiya tha, abhi use re-enact karke.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #96 — `gem_adult_relationship_5k_truth_or_dare_adult_fa352cab08` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`romantic_dares_kissing`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'romantic']`, intensity `4`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `lip_kiss` (`mutual=True`) | status `draft`
- **EN:** Lock eyes with your partner for 20 seconds, then share a kiss that lasts as long as you can hold your breath.
- **HI:** अपने पार्टनर की आँखों में 20 सेकंड तक देखें, फिर इतनी देर तक किस करें जितनी देर आप अपनी सांस रोक सकते हैं।
- **Hinglish:** Apne partner ki aankhon mein 20 seconds tak dekho, phir itni der tak kiss karo jitni der aap apni saans rok sakte ho.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #97 — `gem_adult_relationship_5k_truth_or_dare_adult_8daaa14910` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`romantic_dares_kissing`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'romantic']`, intensity `4`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `lip_kiss` (`mutual=True`) | status `draft`
- **EN:** Give {partner_name} a deep, passionate kiss for at least 15 seconds while everyone else watches in silence.
- **HI:** {partner_name} को कम से कम 15 सेकंड तक गहरा और जोशीला किस करें जबकि बाकी सब लोग चुपचाप देखें।
- **Hinglish:** {partner_name} ko kam se kam 15 seconds tak ek deep aur passionate kiss do, jabki baaki sab log bas dekhte rahein.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #98 — `gem_adult_relationship_5k_truth_or_dare_adult_e21e88ff91` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`romantic_dares_kissing`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `romantic`, tags `['romantic', 'spicy']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `light` (`mutual=True`) | status `draft`
- **EN:** Sit on {partner_name}'s lap for the next two rounds and whisper your most daring fantasy into their ear.
- **HI:** अगले दो राउंड के लिए {partner_name} की गोद में बैठें और उनके कान में अपनी सबसे साहसी कल्पना फुसफुसाएं।
- **Hinglish:** Agale do rounds ke liye {partner_name} ki god mein baitho aur unke kaan mein apni sabse daring fantasy whisper karo.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #99 — `gem_adult_relationship_5k_truth_or_dare_adult_43e820c299` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`romantic_dares_kissing`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `romantic`, tags `['romantic', 'mysterious']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `forehead_cheek_kiss` (`mutual=True`) | status `draft`
- **EN:** Whisper a secret about your relationship to {partner_name} and then give them a lingering kiss on the forehead.
- **HI:** अपने रिश्ते के बारे में {partner_name} को एक रहस्य बताएं और फिर उनके माथे पर एक लंबा किस करें।
- **Hinglish:** Apne relationship ke baare mein {partner_name} ko ek secret batao aur phir unke forehead par ek lingering kiss do.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #100 — `gem_adult_relationship_5k_truth_or_dare_adult_e072016c7e` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`romantic_dares_kissing`) | **Game:** `truth_or_dare` (`dare`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `reckless`, tags `['reckless', 'spicy', 'funny']`, intensity `3`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `light` (`mutual=True`) | status `draft`
- **EN:** Show everyone how you and {partner_name} first met by reenacting the moment with a dramatic, spicy flair.
- **HI:** सबको दिखाएं कि आप और {partner_name} पहली बार कैसे मिले थे, उस पल को एक ड्रामेटिक और स्पाइसी अंदाज़ में दोबारा करके।
- **Hinglish:** Sabko dikhao ki tum aur {partner_name} pehli baar kaise mile the, us moment ko ek dramatic aur spicy andaaz mein reenact karke.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #101 — `gem_adult_relationship_5k_most_likely_to_adult_aa25f88f65` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`multi_couple_challenges`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `romantic`, tags `['romantic', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `MULTI_PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Which couple is most likely to secretly leave the party early to spend quality time alone?
- **HI:** कौन सा कपल सबसे ज्यादा संभावना है कि पार्टी से चुपके से जल्दी निकल जाएगा ताकि वे अकेले वक्त बिता सकें?
- **Hinglish:** Kaunsa couple sabse jaldi party se chupke se nikal jayega taki woh akele waqt bita sake?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #102 — `gem_adult_relationship_5k_most_likely_to_adult_3eb0cd7e68` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`multi_couple_challenges`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'romantic']`, intensity `2`
- **Targeting / Relationships / Contact:** `MULTI_PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to win a petty argument with their partner by using puppy-dog eyes?
- **HI:** कौन अपने पार्टनर के साथ छोटी-मोटी बहस को मासूम आँखों से आसानी से जीत सकता है?
- **Hinglish:** Kaun apne partner ke saath choti-moti argument ko puppy-dog eyes dikhakar asani se jeet lega?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #103 — `gem_adult_relationship_5k_most_likely_to_adult_2c2dab046f` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`multi_couple_challenges`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `MULTI_PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to get insanely jealous if their partner is just being friendly with someone else?
- **HI:** अगर उनका पार्टनर किसी और के साथ फ्रेंडली हो, तो कौन सबसे ज्यादा जलने लगेगा?
- **Hinglish:** Agar uska partner kisi aur ke saath friendly ho, toh kaun sabse zyada jealousy feel karega?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #104 — `gem_adult_relationship_5k_most_likely_to_adult_9b83e91e05` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`multi_couple_challenges`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `savage`, tags `['savage', 'competitive']`, intensity `2`
- **Targeting / Relationships / Contact:** `MULTI_PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Which partner is most likely to buy a ridiculously expensive gift just to show off to the group?
- **HI:** कौन सा पार्टनर ग्रुप के सामने दिखावा करने के लिए सबसे महंगा और बेमतलब का तोहफा खरीदेगा?
- **Hinglish:** Kaunsa partner group ke samne dikhawa karne ke liye sabse mehenga aur faltu ka tohfa khareedega?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #105 — `gem_adult_relationship_5k_most_likely_to_adult_aa93807930` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`multi_couple_challenges`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'chaotic']`, intensity `2`
- **Targeting / Relationships / Contact:** `MULTI_PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to force their partner to take a hundred selfies before they find the perfect one?
- **HI:** परफेक्ट सेल्फी लेने के लिए कौन अपने पार्टनर को सौ फोटो खिंचवाने पर मजबूर करेगा?
- **Hinglish:** Perfect selfie lene ke liye kaun apne partner ko sau photos khinchwane par majboor karega?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #106 — `gem_adult_relationship_5k_most_likely_to_adult_2022b5f05f` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`multi_couple_challenges`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `romantic`, tags `['romantic', 'spicy']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `lip_kiss` (`mutual=True`) | status `draft`
- **EN:** Which player is most likely to start a playful fight just to get a kiss from their partner as an apology?
- **HI:** कौन सिर्फ इस बात के लिए झगड़ा शुरू करेगा ताकि माफी मांगने के बहाने पार्टनर से किस मिल सके?
- **Hinglish:** Kaun sirf isliye jhagda shuru karega taki sorry bolne ke bahane partner se kiss mil sake?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #107 — `gem_adult_relationship_5k_most_likely_to_adult_6f45bb5187` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`multi_couple_challenges`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'awkward']`, intensity `2`
- **Targeting / Relationships / Contact:** `MULTI_PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to fall asleep on the couch while their partner is trying to tell them something deep?
- **HI:** जब पार्टनर उनसे कोई गहरी बात करने की कोशिश कर रहा हो, तो कौन सोफे पर ही सो जाएगा?
- **Hinglish:** Jab partner koi deep baat batane ki koshish kar raha ho, toh kaun sofa pe hi so jayega?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #108 — `gem_adult_relationship_5k_most_likely_to_adult_e7c00a8f8b` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`multi_couple_challenges`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `competitive`, tags `['competitive', 'savage']`, intensity `2`
- **Targeting / Relationships / Contact:** `COUPLE_VS_COUPLE` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Which couple is most likely to win a 'Couple vs Couple' competition because they are too competitive?
- **HI:** कौन सा कपल 'कपल वर्सेस कपल' कॉम्पिटिशन जीत जाएगा क्योंकि वे बहुत ज्यादा कॉम्पिटिटिव हैं?
- **Hinglish:** Kaunsa couple 'couple vs couple' competition jeet jayega kyunki woh bahut zyada competitive hain?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #109 — `gem_adult_relationship_5k_most_likely_to_adult_f358a0e69e` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`multi_couple_challenges`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'funny']`, intensity `2`
- **Targeting / Relationships / Contact:** `MULTI_PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Who is most likely to get caught flirting with their own partner during a serious board game?
- **HI:** सीरियस बोर्ड गेम के दौरान कौन अपने ही पार्टनर के साथ फ्लर्ट करते हुए पकड़ा जाएगा?
- **Hinglish:** Serious board game ke beech mein kaun apne hi partner ke saath flirt karte huye pakda jayega?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #110 — `gem_adult_relationship_5k_most_likely_to_adult_05ae6b51c6` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`multi_couple_challenges`) | **Game:** `most_likely_to` (`nomination`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `romantic`, tags `['romantic', 'wholesome']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `hug` (`mutual=True`) | status `draft`
- **EN:** Who is most likely to be the 'big spoon' every single night without fail?
- **HI:** कौन हर रात बिना चूके 'बिग स्पून' यानी पार्टनर को गले लगाकर सोने वाला होगा?
- **Hinglish:** Kaun har raat bina chuke 'big spoon' yaani partner ko hug karke sone wala hoga?
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #111 — `gem_adult_relationship_5k_rapid_fire_adult_dfa87c6216` [REJECT]
- **Pack / Category:** `adult_relationship_5k` (`couple_vs_couple_competitions`) | **Game:** `rapid_fire` (`rapid`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'savage', 'competitive']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Battle of the Spouses: {couple_1_player_1} and {couple_1_player_2} must debate why their partner is the biggest chaos agent in the room.
- **HI:** स्पाउसेस की जंग: {couple_1_player_1} और {couple_1_player_2} को बहस करनी है कि उनका पार्टनर इस कमरे का सबसे बड़ा 'केओस एजेंट' क्यों है।
- **Hinglish:** Battle of the spouses: {couple_1_player_1} aur {couple_1_player_2} ko debate karna hai ki unka partner is room ka sabse bada 'chaos agent' kyun hai.
- **Evaluation:** Placeholder/targeting mismatch: {couple_1_player_1} on PAIR template.

### #112 — `gem_adult_relationship_5k_rapid_fire_adult_6668de96d1` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`couple_vs_couple_competitions`) | **Game:** `rapid_fire` (`rapid`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `competitive`, tags `['competitive', 'romantic', 'wholesome']`, intensity `2`
- **Targeting / Relationships / Contact:** `MULTI_PAIR` | allowed `['partners', 'spouses']` | contact `forehead_cheek_kiss` (`mutual=True`) | status `draft`
- **EN:** Competitive Affection: {couple_1_player_1} and {couple_2_player_1} compete to see who can give their partner a forehead kiss the fastest.
- **HI:** कॉम्पिटिटिव अफेक्शन: {couple_1_player_1} और {couple_2_player_1} के बीच मुकाबला है कि कौन अपने पार्टनर को सबसे तेज़ी से माथे पर किस कर सकता है।
- **Hinglish:** Competitive affection: {couple_1_player_1} aur {couple_2_player_1} ke beech muqabla hai ki kaun apne partner ko sabse fast forehead pe kiss kar sakta hai.
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #113 — `gem_adult_relationship_5k_rapid_fire_adult_8b9de7d864` [REJECT]
- **Pack / Category:** `adult_relationship_5k` (`couple_vs_couple_competitions`) | **Game:** `rapid_fire` (`rapid`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'competitive', 'chaotic']`, intensity `2`
- **Targeting / Relationships / Contact:** `PAIR` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** Funny Feud: {couple_1_player_1} and {couple_1_player_2} must argue over who is the 'better' cook in a theatrical, over-the-top way.
- **HI:** फनी फ्यूड: {couple_1_player_1} और {couple_1_player_2} को बहुत ही ड्रामेटिक और फनी अंदाज़ में बहस करनी है कि उन दोनों में से 'बेहतर' कुक कौन है।
- **Hinglish:** Funny feud: {couple_1_player_1} aur {couple_1_player_2} ko bahut hi dramatic aur funny andaaz mein bahas karni hai ki un dono mein se 'behtar' cook kaun hai.
- **Evaluation:** Placeholder/targeting mismatch: {couple_1_player_1} on PAIR template.

### #114 — `gem_adult_relationship_5k_rapid_fire_adult_2dc228ad66` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`couple_vs_couple_competitions`) | **Game:** `rapid_fire` (`rapid`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `competitive`, tags `['competitive', 'spicy', 'chaotic']`, intensity `2`
- **Targeting / Relationships / Contact:** `COUPLE_VS_COUPLE` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** {couple_1_player_1} and {couple_2_player_1}, race to list three things your partner does in bed that drive you crazy, first one to finish wins!
- **HI:** {couple_1_player_1} और {couple_2_player_1}, जल्दी से तीन ऐसी बातें बताइए जो आपका पार्टनर बिस्तर पर करता है और आपको पागल कर देती हैं, जो पहले बोलेगा वो जीतेगा!
- **Hinglish:** {couple_1_player_1} aur {couple_2_player_1}, jaldi se aise teen cheezein batao jo aapka partner bed par karta hai aur aapko pagal kar deti hain, jo pehle bolega woh jeetega!
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #115 — `gem_adult_relationship_5k_rapid_fire_adult_ff0925ef1d` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`couple_vs_couple_competitions`) | **Game:** `rapid_fire` (`rapid`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `funny`, tags `['funny', 'competitive', 'chaotic']`, intensity `2`
- **Targeting / Relationships / Contact:** `COUPLE_VS_COUPLE` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** {couple_1_player_1} and {couple_2_player_1}, perform your best impression of your partner when they are super frustrated. Ready, set, go!
- **HI:** {couple_1_player_1} और {couple_2_player_1}, जब आपका पार्टनर बहुत परेशान होता है, तब वो कैसा दिखता है, उसकी मिमिक्री करें। जल्दी शुरू करें!
- **Hinglish:** {couple_1_player_1} aur {couple_2_player_1}, jab aapka partner bohot frustrate hota hai, tab woh kaisa act karta hai, uska impression nikalo. Ready, set, go!
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #116 — `gem_adult_relationship_5k_rapid_fire_adult_34aedfa986` [REJECT]
- **Pack / Category:** `adult_relationship_5k` (`couple_vs_couple_competitions`) | **Game:** `rapid_fire` (`rapid`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'competitive', 'romantic']`, intensity `2`
- **Targeting / Relationships / Contact:** `COUPLE_VS_COUPLE` | allowed `['partners', 'spouses']` | contact `lip_kiss` (`mutual=True`) | status `draft`
- **EN:** {couple_1_player_1} and {couple_2_player_1}, how long was your shortest 'session' ever? The one who says the lowest number gets a kiss from their partner!
- **HI:** {couple_1_player_1} और {couple_2_player_1}, आपका अब तक का सबसे छोटा 'सेशन' कितने समय का था? जो सबसे कम समय बताएगा उसे अपने पार्टनर से एक किस मिलेगी!
- **Hinglish:** {couple_1_player_1} aur {couple_2_player_1}, aapka ab tak ka sabse chhota 'session' kitne time ka tha? Jo sabse kam number bolega usse apne partner se ek kiss milegi!
- **Evaluation:** Borderline explicit bedroom duration bragging with reward kiss; unsuitable tone.

### #117 — `gem_adult_relationship_5k_rapid_fire_adult_aa56d0862e` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`couple_vs_couple_competitions`) | **Game:** `rapid_fire` (`rapid`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `spicy`, tags `['spicy', 'competitive', 'reckless']`, intensity `2`
- **Targeting / Relationships / Contact:** `COUPLE_VS_COUPLE` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** {couple_1_player_1} and {couple_2_player_1}, name the weirdest place you have ever been intimate. First one to answer honestly wins!
- **HI:** {couple_1_player_1} और {couple_2_player_1}, उस सबसे अजीब जगह का नाम बताएं जहाँ आपने कभी इंटीमेट पल बिताए हैं। जो सबसे पहले ईमानदारी से जवाब देगा वो जीतेगा!
- **Hinglish:** {couple_1_player_1} aur {couple_2_player_1}, us sabse ajeeb jagah ka naam batao jahan aapne kabhi intimate moments spend kiye hain. Jo sabse pehle honestly jawab dega, woh jeetega!
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #118 — `gem_adult_relationship_5k_rapid_fire_adult_9683bb5ec8` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`couple_vs_couple_competitions`) | **Game:** `rapid_fire` (`rapid`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `chaotic`, tags `['chaotic', 'competitive', 'spicy']`, intensity `2`
- **Targeting / Relationships / Contact:** `COUPLE_VS_COUPLE` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** {couple_1_player_1} and {couple_2_player_1}, who is more likely to initiate tonight? Don't think, just point at your partner immediately!
- **HI:** {couple_1_player_1} और {couple_2_player_1}, आज रात कौन पहले पहल करेगा? ज़्यादा सोचें नहीं, तुरंत अपने पार्टनर की तरफ इशारा करें!
- **Hinglish:** {couple_1_player_1} aur {couple_2_player_1}, aaj raat kaun pehle start karega? Jyada socho mat, bas turant apne partner ki taraf point karo!
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #119 — `gem_adult_relationship_5k_rapid_fire_adult_ab4d51a592` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`couple_vs_couple_competitions`) | **Game:** `rapid_fire` (`rapid`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `romantic`, tags `['romantic', 'competitive', 'wholesome']`, intensity `2`
- **Targeting / Relationships / Contact:** `COUPLE_VS_COUPLE` | allowed `['partners', 'spouses']` | contact `forehead_cheek_kiss` (`mutual=True`) | status `draft`
- **EN:** {couple_1_player_1} and {couple_2_player_1}, give your partner a 10-second forehead kiss. The couple that stays still the longest while doing it wins!
- **HI:** {couple_1_player_1} और {couple_2_player_1}, अपने पार्टनर को 10 सेकंड के लिए माथे पर किस करें। जो कपल इसे करते समय सबसे ज़्यादा देर तक शांत रहेगा, वो जीतेगा!
- **Hinglish:** {couple_1_player_1} aur {couple_2_player_1}, apne partner ko 10 seconds ke liye forehead par kiss karo. Jo couple isse karte waqt sabse der tak shant rahega, woh jeetega!
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.

### #120 — `gem_adult_relationship_5k_rapid_fire_adult_43d6962907` [ACCEPT]
- **Pack / Category:** `adult_relationship_5k` (`couple_vs_couple_competitions`) | **Game:** `rapid_fire` (`rapid`) | **Maturity:** `adult` (`18+`)
- **Mood / Intensity:** primary `competitive`, tags `['competitive', 'awkward', 'romantic']`, intensity `2`
- **Targeting / Relationships / Contact:** `COUPLE_VS_COUPLE` | allowed `['partners', 'spouses']` | contact `none` (`mutual=False`) | status `draft`
- **EN:** {couple_1_player_1} and {couple_2_player_1}, do a 5-second intense stare-down with your partner. First one to blink or laugh loses the round!
- **HI:** {couple_1_player_1} और {couple_2_player_1}, अपने पार्टनर को 5 सेकंड तक घूरें। जो पहले पलक झपकाएगा या हँसेगा, वो राउंड हार जाएगा!
- **Hinglish:** {couple_1_player_1} aur {couple_2_player_1}, apne partner ko 5 seconds tak ghooro (stare-down). Jo pehle palak jhapkega ya hasega, woh round haar jayega!
- **Evaluation:** Approved candidate (remains DRAFT pending user sign-off); natural EN/HI/Hinglish and accurate metadata.
