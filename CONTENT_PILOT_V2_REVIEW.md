# After Hours — Content Pilot V2 Review (301 Evaluated Master Templates)

> Historical checkpoint from the previous multilingual workflow. See [current implementation status](IMPLEMENTATION_STATUS.md).

> **UPDATED — Live EN + Hinglish Re-Evaluation (2026-12-19, Standalone Hindi Removed & Archived):**  
> **New 2-Language Export:** [generated_pilot_v2_en_hinglish_export.jsonl](content/archive/languages/generated_pilot_v2_en_hinglish_export.jsonl) | **New Metrics:** [pilot_v2_en_hinglish_metrics.json](file:///c:/Users/aryan/Documents/AfterHours/docs/pilot_v2_en_hinglish_metrics.json)  
> - **Re-evaluated:** `301/301` (`78/78` `gemini-3.1-flash-lite` calls, `0` failures, `199,063` tokens, **`$0.055738 USD`**) | **Archived `hi` preserved:** `301/301` (`0` active `hi`) | **Auto-approved:** **`0`**
> - **Gate Funnel:** **`3 / 301` (`1.0%`) passed ALL gates** (`min_dim >= 9` + `adv == accept` + `EN >= 9` + `Hinglish >= 9` + `validate_game_format`) → `human_review_pending` (`draft`); **`298 / 301` rejected** (including **`11` deterministic game-format failures**: `five_second_rule`: 8, `hot_seat`: 2, `this_or_that`: 1).
> - **Scores (Live 2-Locale Run):** Mean **`7.98`**, median **`8.07`**, min **`6.00`**, max **`9.47`** (`15 >= 9.0`, `72` `8.5–8.99`, `79` `8.0–8.49`, `101` `7.0–7.99`, `34` `< 7.0`). *(Offline `hi`-excluded recalc of prior V2 evals gave mean `8.28`, `5/301` passing format+all-gates.)*
> - **Localization Naturalness:** EN mean **`8.99`** (`min=8`, `285/301 >= 9`), Hinglish mean **`8.87`** (`min=6`, `268/301 >= 9`).
> - **Weakest Dimensions (true remaining bottleneck — content craft, not language):** `replayability` (`7.18`, `30/301 >= 9`), `originality` (`7.33`, `51/301 >= 9`), `creativity` (`7.47`, `66/301 >= 9`), `unpredictability` (`7.50`, `73/301 >= 9`), `intensity_accuracy` (`7.57`, `59/301 >= 9`), `entertainment_value` (`7.74`, `76/301 >= 9`), `cultural_relevance` (`7.83`, `44/301 >= 9`).
> - **3 Passing Templates (`human_review_pending`, `draft`, awaiting human approval):**
>   1. `would_you_rather` · `normal` · `funny` · `ALL_PLAYERS` · I3 (`9.47`, min `9.0`): *"Would you rather speak in an unshakeable, fake foreign accent for a week or have to end every single sentence you speak with a random, loud animal sound?"*
>   2. `two_truths_and_a_lie` · `normal` · `mysterious` · `INDIVIDUAL` · I3 (`9.20`, min `9.0`): *"Share three weird items you still keep from your childhood. Two are genuine relics with a backstory, but one is a completely made-up object from a fake memory. The group has to spot the 'haunted' lie."*
>   3. `two_truths_and_a_lie` · `normal` · `nostalgic` · `ALL_PLAYERS` · I2 (`9.20`, min `9.0`): *"Describe three wild anecdotes from a 'lost year' in your life. Two stories actually happened, while one is an elaborate fabrication of a life path you almost took but never did."*
> - **Historical 3-Locale Export (for provenance):** [generated_pilot_v2_export.jsonl](content/archive/languages/generated_pilot_v2_export.jsonl) | [pilot_v2_metrics.json](file:///c:/Users/aryan/Documents/AfterHours/docs/pilot_v2_metrics.json).

---

## 1. Pilot V1 → Pilot V2 Quality Improvement (Historical 3-Locale Calibrated 15-Dimension Rubric)

| Metric | Pilot V1 Re-Evaluated (N=120) | Pilot V2 Multi-Stage QA (N=301) | Delta |
|---|---:|---:|---:|
| Mean Overall Score (`1..10`) | **6.97** | **8.19** | **+1.22** |
| Median Overall Score | — | **8.27** | — |
| Max Overall Score | — | **9.40** | — |
| Min Dimension Floor | **2.0** | **3.0** | **+1.0** |
| Items Scoring `>= 9.0` Overall | — | **25 / 301** (8.3%) | — |
| Items Scoring `8.5–8.99` Overall | — | **75 / 301** (24.9%) | — |
| Passing ALL 15 Dims `>= 9.0` + Adv `accept` + All 3 Locales `>= 9.0` | **0 / 120** | **0 / 301** | Still blocked (see §4) |
| Adversarial Verdicts (`accept` / `revise` / `discard`) | — | **138 / 29 / 134** | Targeted edits: **124** |
| Actual Tokens / USD Cost | — | **564,862** tokens / **$0.158175** | Elapsed: **824.81s** |

## 2. Evaluator Model Comparison (Same 5-Prompt Benchmark)

| Model | Status | Latency | Entertainment Scores | Mean |
|---|---|---:|---|---:|
| `gemini-3.1-flash-lite` | ok | 4.68s | `[8, 7, 9, 8, 9]` | 8.2 |
| `gemini-3.5-flash-lite` | ok | 2.44s | `[8, 7, 9, 8, 9]` | 8.2 |
| `gemini-3-flash-preview` | ok | 6.65s | `[8, 7, 9, 7, 8]` | 7.8 |

## 3. Exact Score Distributions (Dimensions, Languages, Moods, Games)

### All 15 Rubric Dimensions
| Dimension | Mean | Median | Min | Count `>= 9` |
|---|---:|---:|---:|---:|
| `replayability` | 7.37 | 7.0 | 4 | 33 / 301 |
| `originality` | 7.56 | 8.0 | 3 | 61 / 301 |
| `creativity` | 7.64 | 8.0 | 4 | 69 / 301 |
| `unpredictability` | 7.64 | 8.0 | 3 | 70 / 301 |
| `intensity_accuracy` | 7.75 | 8.0 | 5 | 62 / 301 |
| `entertainment_value` | 7.86 | 8.0 | 5 | 71 / 301 |
| `localization_quality` | 7.89 | 8.0 | 5 | 39 / 301 |
| `cultural_relevance` | 8.05 | 8.0 | 6 | 64 / 301 |
| `mood_accuracy` | 8.46 | 9.0 | 5 | 151 / 301 |
| `game_compatibility` | 8.46 | 9.0 | 5 | 151 / 301 |
| `relationship_relevance` | 8.46 | 8.0 | 7 | 136 / 301 |
| `social_interaction_potential` | 8.59 | 9.0 | 6 | 165 / 301 |
| `natural_wording` | 8.74 | 9.0 | 7 | 223 / 301 |
| `age_suitability` | 9.20 | 9.0 | 6 | 268 / 301 |
| `instruction_clarity` | 9.24 | 9.0 | 6 | 264 / 301 |

### All 3 Languages
| Locale | Mean | Median | Min | Count `>= 9` |
|---|---:|---:|---:|---:|
| `en` | 9.24 | 9.0 | 8 | 300 / 301 |
| `hi` | 7.95 | 8.0 | 5 | 49 / 301 |
| `hinglish` | 9.29 | 9.0 | 6 | 284 / 301 |

### All 13 Moods
| Mood | N | Mean | Min | Max |
|---|---:|---:|---:|---:|
| `savage` | 50 | 8.49 | 6.40 | 9.40 |
| `reckless` | 17 | 8.31 | 7.13 | 9.07 |
| `spicy` | 13 | 8.29 | 7.07 | 8.93 |
| `mysterious` | 29 | 8.28 | 6.27 | 9.20 |
| `funny` | 56 | 8.24 | 6.73 | 9.20 |
| `chaotic` | 33 | 8.19 | 5.80 | 9.13 |
| `awkward` | 22 | 8.12 | 6.47 | 9.40 |
| `icebreaker` | 7 | 8.09 | 7.60 | 8.40 |
| `deep` | 15 | 8.04 | 7.47 | 8.60 |
| `nostalgic` | 11 | 8.03 | 7.73 | 8.53 |
| `competitive` | 19 | 7.94 | 7.00 | 8.73 |
| `romantic` | 21 | 7.80 | 6.60 | 8.87 |
| `wholesome` | 8 | 7.77 | 6.80 | 9.27 |

### All 12 Games
| Game | N | Mean | Min | Max |
|---|---:|---:|---:|---:|
| `this_or_that` | 10 | 8.51 | 8.00 | 9.20 |
| `wrong_answers_only` | 35 | 8.44 | 7.33 | 9.40 |
| `hot_seat` | 30 | 8.42 | 7.47 | 9.20 |
| `truth_or_dare` | 61 | 8.21 | 6.60 | 9.07 |
| `most_likely_to` | 31 | 8.20 | 5.80 | 9.27 |
| `finish_the_sentence` | 27 | 8.14 | 6.40 | 9.20 |
| `two_truths_and_a_lie` | 12 | 8.13 | 7.60 | 8.80 |
| `rapid_fire` | 33 | 8.11 | 7.20 | 9.07 |
| `would_you_rather` | 21 | 8.07 | 6.53 | 9.20 |
| `never_have_i_ever` | 23 | 7.95 | 6.47 | 9.40 |
| `friendship_test` | 9 | 7.90 | 6.80 | 8.80 |
| `five_second_rule` | 9 | 7.81 | 6.27 | 9.13 |

## 4. Honest Root-Cause Findings Blocking Full 25K Approval

1. **Hindi (`hi`) is the #1 Blocker (`mean 7.95`, `49/301 >= 9`):** By contrast, `en` hit **`9.24` (`300/301 >= 9`)** and `hinglish` hit **`9.29` (`284/301 >= 9`)**. Almost every top item scoring `9.20–9.40` overall with `adversarial=accept` failed the strict floor *solely* because Devanagari Hindi scored `7–8`. **Fix before full run:** split Hindi cultural adaptation into its own dedicated post-approval localization stage rather than bundling it in the same JSON generation call.
2. **Game-Mechanic Drift in Top Concepts:** Several wild `9.2` concepts drifted across formats (e.g., a `this_or_that` item phrased as a LinkedIn-roast dare, a `hot_seat` item phrased as a 30-second TED Talk dare, a `hot_seat` item inventing a hidden-role mini-game). **Fix before full run:** add deterministic format assertions per game (`would_you_rather` / `this_or_that` require 2 options + binary wording; `wrong_answers_only` starts with `Wrong answers only:`; `finish_the_sentence` ends with `...`; `never_have_i_ever` starts with `Never have I ever`).
3. **Replayability & Originality Ceiling (`7.37` / `7.56` mean):** Strict critic scoring rightly resists handing out `9/10` on `replayability` and `originality` across every prompt. Before full 25K generation, calibrate the AI rubric against **human playtest ratings** (`PlaytestFeedback`) on a 50-item blind review subset — do NOT silently lower the threshold.
4. **Allocations & Targeting Coverage:** `core_20k:normal` (68, mean `8.24`), `core_20k:teen` (73, mean `8.05`), `core_20k:adult` (85, mean `8.40`), `adult_relationship_5k:adult` (75, mean `8.06`); all 7 targeting types covered (`ALL_PLAYERS`: 97, `INDIVIDUAL`: 69, `PAIR`: 69, `SUBGROUP`: 25, `COUPLE_VS_COUPLE`: 22, `TEAM`: 17, `MULTI_PAIR`: 2); all 5 intensities covered (`1`: 2, `2`: 114, `3`: 116, `4`: 60, `5`: 9).

**Gate Decision:** **HOLD full 25,000-template generation.** Fix dedicated Hindi pass + deterministic game-format guards + human calibration first, then approve revised budget ([CONTENT_GENERATION_COST_REPORT.md](file:///c:/Users/aryan/Documents/AfterHours/CONTENT_GENERATION_COST_REPORT.md)).

---

## 5. Complete 301-Template Pilot V2 Catalog (Sorted by Overall Score)

### #1 — `gemv2_core_20k_never_have_i_ever_adult_549961e328` [Overall 9.4/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `awkward` (['awkward', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `5` | Contact: `none` | Revised: `1`
- **EN (9/10):** Never have I ever sent a thirsty text meant for my crush to my parent or boss and prayed for a sudden meteor strike.
- **HI (8/10):** मैंने कभी अपने क्रश को भेजा जाने वाला गंदा मैसेज गलती से मम्मी या बॉस को भेज दिया और ज़मीन में समा जाने की दुआ की।
- **Hinglish (10/10):** Never have I ever koi thirsty text jo crush ke liye tha, galti se mom ya boss ko bhej diya aur kaash zameen phat jaye wali situation ho gayi.
- **Dimensions <9:** `{'localization_quality': 8}` | **Adv Flags:** `None`

### #2 — `gemv2_core_20k_wrong_answers_only_adult_4d07b7fc4f` [Overall 9.4/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Wrong answers only: Assign each player a pretentious 'cult leader' title based on their most neurotic habit, using peak wellness-influencer buzzwords.
- **HI (8/10):** Galat jawab dein: Har player ki sabse ajeeb aadat ke liye ek pretentious 'cult leader' title dein, jo ek dum toxic wellness influencer jaise buzzwords se bhara ho.
- **Hinglish (10/10):** Wrong answers only: Har player ki sabse neurotic aadat ke liye ek pretentious 'cult leader' title do, jo ek dum peak toxic wellness-influencer vibe de.
- **Dimensions <9:** `{'localization_quality': 8}` | **Adv Flags:** `None`

### #3 — `gemv2_core_20k_wrong_answers_only_adult_4df85259a8` [Overall 9.33/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (10/10):** Wrong answers only: Draft a brutal, legally binding 'Terms of Service' for dating {player_name}, featuring a non-negotiable, massive cancellation fee for their most toxic quirk.
- **HI (8/10):** Galat jawab dein: {player_name} ko date karne ke liye ek brutal, legally binding 'Terms of Service' agreement likhein, jismein unki sabse toxic aadat ke liye heavy cancellation fee ho.
- **Hinglish (10/10):** Wrong answers only: {player_name} ko date karne ke liye ek brutal, legally binding 'Terms of Service' agreement draft karo, jismein unki sabse toxic aadat ke liye non-negotiable cancellation fee ho.
- **Dimensions <9:** `{'localization_quality': 8}` | **Adv Flags:** `None`

### #4 — `gemv2_core_20k_most_likely_to_normal_b02114394d` [Overall 9.27/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `most_likely_to` (`nomination`) | `normal` | Mood: `wholesome` (['wholesome', 'savage']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Who is most likely to win a 'Nicest Person' award despite having the inner monologue of a supervillain?
- **HI (8/10):** कौन 'सबसे अच्छे इंसान' का अवार्ड जीतेगा जबकि मन ही मन वो किसी विलेन जैसा सोचता है?
- **Hinglish (9/10):** Kaun 'Nicest Person' award jeetega jabki unka inner monologue ek supervillain jaisa hota hai?
- **Dimensions <9:** `{'localization_quality': 8}` | **Adv Flags:** `None`

### #5 — `gemv2_core_20k_this_or_that_normal_7b9625fa87` [Overall 9.2/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `this_or_that` (`binary`) | `normal` | Mood: `funny` (['funny', 'savage']) | Concept: `friendly_roasting` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Draft a dramatic, unhinged LinkedIn recommendation for {friend_name} highlighting their most chaotic personality trait using absurd corporate buzzwords.
- **HI (8/10):** {friend_name} के लिए एक नाटकीय और पागलपन भरी लिंक्डइन रिकमेंडेशन लिखें, जिसमें उनके सबसे अजीब व्यवहार को कॉर्पोरेट बज़वर्ड्स के साथ जोड़ें।
- **Hinglish (9/10):** {friend_name} ke liye ek dramatic aur thodi crazy LinkedIn recommendation likho, jisme unki sabse chaotic personality trait ko absurd corporate buzzwords ke sath highlight karo.
- **Dimensions <9:** `{'localization_quality': 8}` | **Adv Flags:** `None`

### #6 — `gemv2_core_20k_hot_seat_teen_71d77718ee` [Overall 9.2/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `hot_seat` (`hot_seat`) | `teen` | Mood: `mysterious` (['mysterious', 'chaotic']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** One player is the Shadow; you must subtly steer the group's conversation toward a forbidden word without anyone catching on.
- **HI (7/10):** एक खिलाड़ी 'परछाई' है; आपको पूरी बातचीत को चतुराई से एक वर्जित शब्द की ओर ले जाना है, बिना किसी को भनक लगे।
- **Hinglish (9/10):** Ek player 'Shadow' hai; tumhe group ki puri conversation ko smarty ek forbidden word ki taraf steer karna hai, bina kisi ko pata chale.
- **Dimensions <9:** `{'localization_quality': 7}` | **Adv Flags:** `None`

### #7 — `gemv2_core_20k_hot_seat_teen_74edb32ed4` [Overall 9.2/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `hot_seat` (`hot_seat`) | `teen` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `MULTI_PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Deliver a 30-second TED Talk proving why the person to your left is definitely a secret agent living a double life.
- **HI (8/10):** 30 सेकंड का TED टॉक दें और साबित करें कि आपके बाईं ओर बैठा व्यक्ति असल में एक अंडरकवर सीक्रेट एजेंट है।
- **Hinglish (10/10):** 30 second ka TED talk do aur prove karo ki tumhare left mein baitha insaan asal mein ek undercover secret agent hai.
- **Dimensions <9:** `{'localization_quality': 8}` | **Adv Flags:** `None`

### #8 — `gemv2_core_20k_hot_seat_adult_4037add072` [Overall 9.2/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** If everyone started a black-market business based on current skills, whose enterprise collapses first due to incompetence?
- **HI (8/10):** अगर हर कोई अपनी स्किल्स के दम पर कोई अवैध बिजनेस शुरू करे, तो किसकी दुकान सबसे पहले बंद होगी?
- **Hinglish (9/10):** Agar sab apni skills ke dum par koi black-market business shuru kare, toh sabse pehle kiska dhanda band hoga?
- **Dimensions <9:** `{'cultural_relevance': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #9 — `gemv2_adult_relationship_5k_would_you_rather_adult_94378625bf` [Overall 9.2/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (bold_relationship_questions) | `would_you_rather` (`dilemma`) | `adult` | Mood: `savage` (['savage', 'romantic', 'deep']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Would you rather be the 'perfect' power couple everyone envies on social media, or be completely invisible to the world while being madly, intensely obsessed with each other in private?
- **HI (8/10):** क्या आप सोशल मीडिया पर वो 'परफेक्ट' पावर कपल बनना चाहेंगे जिससे सब जलते हैं, या दुनिया की नजरों से दूर रहकर एक-दूसरे के प्यार में पूरी तरह पागल रहना पसंद करेंगे?
- **Hinglish (9/10):** Would you rather social media par woh 'perfect' power couple banna chahenge jisse sab jalte hain, ya duniya ki nazron se door rehkar ek-dusre ke pyaar mein poori tarah paagal rehna pasand karenge?
- **Dimensions <9:** `{'unpredictability': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #10 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_34d28b4e18` [Overall 9.2/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `savage` (['savage', 'funny', 'awkward']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** I am 100% convinced that the most chaotic and soul-crushing way to dump someone is by using a...
- **HI (8/10):** मैं 100% यकीन से कह सकता हूँ कि किसी का दिल तोड़ने का सबसे ज्यादा चाओटिक और घटिया तरीका है...
- **Hinglish (10/10):** Main 100% yakeen se keh sakta hoon ki kisi ka dil todne ka sabse zyada chaotic aur ghatiya tareeka hai...
- **Dimensions <9:** `{'localization_quality': 8}` | **Adv Flags:** `None`

### #11 — `gemv2_core_20k_five_second_rule_teen_c00b2dc323` [Overall 9.13/10 | Min 6.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `five_second_rule` (`five_second`) | `teen` | Mood: `chaotic` (['chaotic', 'funny', 'savage']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Point to the player most likely to commit a bizarre felony involving a fancy pastry and a heavy-duty lawnmower.
- **HI (6/10):** उस खिलाड़ी की तरफ इशारा करें जो किसी महंगी पेस्ट्री और घास काटने वाली बड़ी मशीन का इस्तेमाल करके कोई अजीब सा अपराध कर सकता है।
- **Hinglish (9/10):** उस प्लेयर की तरफ पॉइंट करो जो किसी फैंसी पेस्ट्री और हैवी-ड्यूटी लॉन-मोवर का इस्तेमाल करके कोई बहुत ही अजीब क्राइम कर सकता है।
- **Dimensions <9:** `{'cultural_relevance': 7, 'localization_quality': 6}` | **Adv Flags:** `None`

### #12 — `gemv2_core_20k_wrong_answers_only_adult_a39d45e41e` [Overall 9.13/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Submit a 'vibe check' score for the room based on 'catastrophic potential' and justify it with a fake fact about someone's childhood.
- **HI (8/10):** Galat jawab dein: 'Catastrophic potential' ke basis par room ka 'vibe check' score dein, aur kisi ke bachpan ke baare mein ek jhootha fact batakar justify karein.
- **Hinglish (10/10):** Wrong answers only: 'Catastrophic potential' ke basis pe room ka 'vibe check' score do, aur ise justify karo kisi ke childhood ke baare mein ek wild jhoothe fact ke saath.
- **Dimensions <9:** `{'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `['Fake facts about childhood can be genuinely uncomfortable', 'Vibe check is overused']`

### #13 — `gemv2_core_20k_hot_seat_adult_6dd2b050cf` [Overall 9.13/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Convince the room that a bizarre personal phobia you just invented is a medically recognized condition.
- **HI (8/10):** कमरे में सबको यकीन दिलाएं कि आपको जो अजीब सा डर है वो असल में एक मेडिकल बीमारी है।
- **Hinglish (9/10):** Room mein sabko yakeen dilao ki aapko jo ajeeb sa darr hai wo asal mein ek medically recognized bimari hai.
- **Dimensions <9:** `{'relationship_relevance': 8, 'cultural_relevance': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #14 — `gemv2_core_20k_truth_or_dare_normal_cf55d911bb` [Overall 9.07/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `reckless` (['reckless', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Type a controversial 'hot take' on your phone and pass it; the next person must defend it while you do everything to sabotage their argument and make them laugh.
- **HI (8/10):** अपने फोन पर कोई विवादित 'हॉट टेक' लिखें और उसे पास करें; अगला खिलाड़ी उसे डिफेंड करेगा और आपको उनकी बहस को फेल करने और उन्हें हंसाने की पूरी कोशिश करनी होगी।
- **Hinglish (9/10):** Apne phone pe koi controversial 'hot take' likho aur pass karo; agla banda use defend karega aur tumhe unka argument sabotage karke unhe hasane ki puri koshish karni hai.
- **Dimensions <9:** `{'age_suitability': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #15 — `gemv2_core_20k_finish_the_sentence_teen_30dbda7af5` [Overall 9.07/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `chaotic` (['chaotic', 'savage']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** If this group were stranded in a dystopian survival movie, the first person to betray us for a bag of chips would be...
- **HI (9/10):** अगर हम सब एक सर्वाइवल मूवी के बीच फंस जाएं, तो चिप्स के एक पैकेट के लिए सबसे पहले हमें धोखा देने वाला इंसान होगा...
- **Hinglish (10/10):** Agar hum sab ek survival movie ke beech phans jaayein, toh chips ke ek packet ke liye sabse pehle humein dhokha dene wala insaan hoga...
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'cultural_relevance': 8}` | **Adv Flags:** `None`

### #16 — `gemv2_core_20k_wrong_answers_only_adult_c10c7b49e3` [Overall 9.07/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Pitch the most pretentious rebranding campaign for {player_name}'s most embarrassing social media post.
- **HI (8/10):** Galat jawab dein: {player_name} ki sabse sharmnaak social media post ke liye sabse pretentious rebranding campaign pitch karein.
- **Hinglish (10/10):** Wrong answers only: {player_name} ki sabse embarrassing social media post ke liye ek pretentious rebranding campaign pitch karo.
- **Dimensions <9:** `{'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #17 — `gemv2_core_20k_rapid_fire_adult_dc14ce3db3` [Overall 9.07/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `chaotic` (['chaotic', 'awkward']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (10/10):** {player_name}, justify how accidentally liking your ex's 2014 throwback photo while we are all hanging out was actually a genius, calculated tactical move.
- **HI (9/10):** {player_name}, साबित करो कि सबके सामने एक्स की 2014 की पुरानी फोटो लाइक करना कोई गलती नहीं, बल्कि एक जीनियस मास्टरस्ट्रोक था।
- **Hinglish (10/10):** {player_name}, saabit karo ki sabke saamne ex ki 2014 ki purani photo like karna koi galti nahi, balki ek genius masterstroke tha.
- **Dimensions <9:** `{'replayability': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #18 — `gemv2_core_20k_most_likely_to_normal_575eedfa4c` [Overall 9.0/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `most_likely_to` (`nomination`) | `normal` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who is most likely to start a slow, dramatic clap at a funeral just to see if everyone else follows along?
- **HI (8/10):** कौन किसी के अंतिम संस्कार में धीरे-धीरे और ड्रामेटिक ताली बजाना शुरू कर देगा, बस ये देखने के लिए कि बाकी लोग भी साथ देते हैं या नहीं?
- **Hinglish (9/10):** Kaun kisi ke funeral mein slow aur dramatic clap shuru kar dega, bas ye check karne ke liye ki baaki log bhi follow karte hain ya nahi?
- **Dimensions <9:** `{'age_suitability': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #19 — `gemv2_core_20k_would_you_rather_normal_2dd9ed452b` [Overall 9.0/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `would_you_rather` (`dilemma`) | `normal` | Mood: `mysterious` (['mysterious', 'savage']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Would you rather be haunted by a ghost that only critiques your life choices or have a future version of yourself show up randomly to drop disappointing spoilers?
- **HI (8/10):** क्या आप एक ऐसे भूत से परेशान होना चाहेंगे जो सिर्फ आपकी लाइफ चॉइसेस पर कमेंट करे या अपने भविष्य के रूप से जो अचानक आकर आपकी लाइफ के बेकार स्पॉइलर दे?
- **Hinglish (10/10):** Kya aap ek aise bhoot se pareshan hona chahenge jo sirf aapki life choices par comment kare ya apne future version se jo achanak aakar aapki life ke bekaar spoilers de?
- **Dimensions <9:** `{'relationship_relevance': 8, 'cultural_relevance': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #20 — `gemv2_core_20k_five_second_rule_teen_59fa053d5b` [Overall 9.0/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `five_second_rule` (`five_second`) | `teen` | Mood: `savage` (['chaotic', 'savage', 'funny']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Give a 5-second dramatic eulogy for the version of {target_name} that existed before their current questionable haircut.
- **HI (7/10):** {target_name} के उस पुराने अवतार को याद करते हुए ५ सेकंड का भावुक शोक संदेश दें, जो उनके इस अजीब हेयरकट से पहले हुआ करता था।
- **Hinglish (9/10):** {target_name} के उस पुराने वर्शन को याद करते हुए 5 सेकंड की एक ड्रामाटिक श्रद्धांजलि दो, जो उनके इस अजीब हेयरकट के पहले जिंदा था।
- **Dimensions <9:** `{'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 7}` | **Adv Flags:** `None`

### #21 — `gemv2_core_20k_truth_or_dare_adult_e00ad8a044` [Overall 9.0/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (10/10):** Confess one dark secret and one masterfully crafted lie. The group must vote to identify the lie, but you must defend your fabricated story for three intense rounds.
- **HI (8/10):** एक गहरा राज और एक पूरी तरह से बनावटी झूठ बताएं। ग्रुप वोट करेगा कि झूठ क्या है, लेकिन आपको अपने उस मनगढ़ंत झूठ का तीन राउंड तक डटकर बचाव करना होगा।
- **Hinglish (9/10):** Ek dark secret aur ek masterfully crafted jhoot share karo. Group vote karega ki jhoot kya hai, lekin tumhe apne us fabricated story ko teen rounds tak datkar defend karna hoga.
- **Dimensions <9:** `{'originality': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #22 — `gemv2_core_20k_wrong_answers_only_adult_299598f787` [Overall 9.0/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `savage` (['savage', 'reckless']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (10/10):** Wrong answers only: Pitch an absurdly expensive, world-changing startup idea that relies exclusively on {player_name}'s complete lack of impulse control.
- **HI (8/10):** Galat jawab dein: Ek ultra-expensive, duniya badalne wala startup idea pitch karein, jo poori tarah se {player_name} ke zero impulse control par tika ho.
- **Hinglish (10/10):** Wrong answers only: Ek ultra-expensive, world-changing startup idea pitch karo, jo poori tarah se {player_name} ke zero impulse control par depend karta ho.
- **Dimensions <9:** `{'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #23 — `gemv2_core_20k_rapid_fire_adult_44d49cd776` [Overall 9.0/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (10/10):** {player_name} and {target_name}, perform a high-stakes auction-style breakup scene right now!
- **HI (9/10):** {player_name} और {target_name}, अभी इसी वक्त एक हाई-स्टेक्स नीलामी वाली ब्रेकअप सीन परफॉर्म करो!
- **Hinglish (10/10):** {player_name} aur {target_name}, abhi isi waqt ek high-stakes neelami wali breakup scene perform karo!
- **Dimensions <9:** `{'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8}` | **Adv Flags:** `None`

### #24 — `gemv2_core_20k_hot_seat_adult_e72faafda1` [Overall 9.0/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Deliver an enthusiastic elevator pitch to convince a venture capitalist to invest in your failing lifestyle brand of artisanal anxiety.
- **HI (7/10):** अपने 'आर्टिसनल एंग्जायटी' के फेल ब्रांड में निवेश करने के लिए किसी को मनाने का एक जोशीला पिच दें।
- **Hinglish (9/10):** Apne 'artisanal anxiety' ke fail brand mein invest karne ke liye kisi ko manane ka ek joshila pitch do.
- **Dimensions <9:** `{'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 7}` | **Adv Flags:** `['Too much performance pressure', 'Sounds like a corporate workshop exercise', 'Not funny enough to justify the effort']`

### #25 — `gemv2_core_20k_hot_seat_adult_f91d4d2b93` [Overall 9.0/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Perform the exact 'I'm definitely listening' facial expression you fake when someone forces you to watch their painfully boring video for way too long.
- **HI (8/10):** वह 'मैं बहुत ध्यान से सुन रहा हूँ' वाली झूठी मुस्कान बनाकर दिखाएं जो आप तब देते हैं जब कोई आपको जबरदस्ती अपना बोरिंग वीडियो दिखाता है।
- **Hinglish (9/10):** Wo 'main bahut dhyan se sun raha hoon' wali jhoothi muskaan bana kar dikhao jo aap tab dete ho jab koi aapko zabardasti apna boring video dikhata hai.
- **Dimensions <9:** `{'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #26 — `gemv2_core_20k_this_or_that_normal_648a4d2743` [Overall 8.93/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `this_or_that` (`binary`) | `normal` | Mood: `funny` (['funny', 'chaotic']) | Concept: `improvisation` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Pitch a disastrous high-end restaurant concept where the 'gimmick' makes eating as physically difficult and ridiculous as possible.
- **HI (8/10):** एक ऐसे घटिया और अजीब हाई-एंड रेस्टोरेंट का आइडिया दें जहां खाना खाना किसी जंग लड़ने जैसा मुश्किल हो।
- **Hinglish (9/10):** Ek aise ghatiya aur weird high-end restaurant ka idea pitch karo jahan khana khana kisi jung ladne jaisa mushkil aur ridiculous ho.
- **Dimensions <9:** `{'cultural_relevance': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #27 — `gemv2_core_20k_truth_or_dare_teen_d740195432` [Overall 8.93/10 | Min 8.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Draft a 'Terms and Conditions' contract for dating you, highlighting all your glitchy personality bugs. Someone else must act as your lawyer to defend these clauses before the group.
- **HI (8/10):** अपने साथ डेटिंग करने के लिए एक 'शर्तें और नियम' का कॉन्ट्रैक्ट लिखो, अपनी सारी अजीब आदतों को हाईलाइट करके। किसी और को तुम्हारा वकील बनकर ग्रुप के सामने इनका बचाव करना होगा।
- **Hinglish (10/10):** Apne saath date karne ke liye 'Terms and Conditions' contract draft karo, apne saare personality bugs highlight karke. Room ka koi aur tumhara lawyer ban kar in clauses ko group ke samne defend karega.
- **Dimensions <9:** `{'cultural_relevance': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #28 — `gemv2_core_20k_wrong_answers_only_teen_65d3797d99` [Overall 8.93/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `funny` (['funny', 'savage']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Write a Yelp review for your partner treating your entire relationship as a 'failed dining experience' and add a manager response.
- **HI (9/10):** Sirf galat jawab den: Apne partner ke liye Yelp review likho jaise tumhara rishta ek 'failed dining experience' tha, aur 'manager response' bhi add karo.
- **Hinglish (10/10):** Sirf galat jawab den: Apne partner ke liye Yelp review likho jaise tumhara poora relationship ek 'failed dining experience' tha, aur ek 'manager response' bhi likho.
- **Dimensions <9:** `{'age_suitability': 8, 'replayability': 8}` | **Adv Flags:** `None`

### #29 — `gemv2_core_20k_wrong_answers_only_teen_d67169fb45` [Overall 8.93/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `mysterious` (['mysterious', 'funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Start an epic urban legend about a cursed object here; if someone hesitates while adding a sentence, they become the object.
- **HI (8/10):** Sirf galat jawab den: Yahan kisi cursed cheez ke baare mein urban legend shuru karo; agar koi sentence add karte hue hichkichaya, toh wo wahi cheez ban jayega.
- **Hinglish (10/10):** Sirf galat jawab den: Yahan kisi cursed cheez ke baare mein ek epic urban legend shuru karo; agar koi sentence add karte hue 3 second se zyada ruk gaya, toh wo 'cursed object' ban jayega.
- **Dimensions <9:** `{'cultural_relevance': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too abstract', "Lacks clear rules for the 'cursed object' mechanic"]`

### #30 — `gemv2_core_20k_truth_or_dare_adult_be6facd0c2` [Overall 8.93/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `mysterious` (['mysterious', 'chaotic']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** You are the designated 'saboteur' of the conversation. Steer the group toward the word 'forbidden' without anyone catching on that you are orchestrating the flow.
- **HI (7/10):** आप बातचीत के 'सैवोटर' हैं। ग्रुप को 'forbidden' शब्द की तरफ मोड़ें और किसी को भनक भी न लगने दें कि आप पूरी बातचीत को मैनिपुलेट कर रहे हैं।
- **Hinglish (9/10):** Tum conversation ke 'saboteur' ho. Group ko 'forbidden' word ki taraf steer karo aur kisi ko bhanak bhi nahi lagni chahiye ki tum poori baat manipulate kar rahe ho.
- **Dimensions <9:** `{'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too mentally taxing for a party setting', 'Requires constant monitoring of the conversation which kills flow', 'Likely to be ignored by other players']`

### #31 — `gemv2_core_20k_truth_or_dare_adult_5904d0058d` [Overall 8.93/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `spicy` (['spicy', 'romantic']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (10/10):** {player_name} and {target_name}: Improvise a heated argument over a boring chore like doing dishes, but perform it as if you are secretly and hopelessly in love with each other.
- **HI (9/10):** {player_name} और {target_name}: बर्तन धोने जैसे बोरिंग काम को लेकर एक गर्मागर्म बहस करें, लेकिन ऐसे अभिनय करें जैसे आप दोनों एक-दूसरे के प्यार में पागल हैं।
- **Hinglish (10/10):** {player_name} aur {target_name}: Bartan dhone jaise boring kaam par ek garma-garam argument karo, lekin aise act karo jaise tum dono ek-dusre ke pyaar mein pagal ho.
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'unpredictability': 8, 'replayability': 8}` | **Adv Flags:** `None`

### #32 — `gemv2_core_20k_truth_or_dare_adult_77d565a4a7` [Overall 8.93/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `mysterious` (['mysterious', 'savage']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** One player writes an unpopular opinion about someone in the room. Others must guess the author based on the tone to reveal group tensions.
- **HI (8/10):** एक खिलाड़ी कमरे में मौजूद किसी व्यक्ति के बारे में एक अनपेक्षित राय लिखता है। बाकियों को टोन के आधार पर लेखक का अनुमान लगाना है ताकि तनाव का पता चल सके।
- **Hinglish (10/10):** Ek player room mein kisi ke baare mein ek unpopular opinion likhta hai. Baakiyon ko tone ke basis par author guess karna hai taaki group tension reveal ho.
- **Dimensions <9:** `{'cultural_relevance': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['High risk of genuine hurt feelings', 'Awkward for the wrong reasons']`

### #33 — `gemv2_core_20k_never_have_i_ever_adult_604fa24660` [Overall 8.93/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Never have I ever used a 'smooth' pickup line so cringeworthy that the silence that followed was physically painful.
- **HI (8/10):** मैंने कभी कोई ऐसी 'स्मूथ' पिकअप लाइन इस्तेमाल की है कि उसके बाद की खामोशी बर्दाश्त से बाहर थी।
- **Hinglish (10/10):** Never have I ever koi aisi 'smooth' pickup line boli ho ki uske baad jo awkward silence aaya, woh unbearable tha.
- **Dimensions <9:** `{'creativity': 8, 'originality': 7, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #34 — `gemv2_core_20k_wrong_answers_only_adult_a535887118` [Overall 8.93/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `funny` (['funny', 'savage']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: {player_name}, act as a pretentious lifestyle coach and offer an absurdly expensive ritual to fix {target_name}'s 'internal crisis'.
- **HI (8/10):** Galat jawab dein: {player_name}, ek pretentious lifestyle coach bankar {target_name} ke 'internal crisis' ko fix karne ke liye koi mehenga aur ajeeb ritual batayein.
- **Hinglish (10/10):** Wrong answers only: {player_name}, ek pretentious lifestyle coach bano aur {target_name} ke 'internal crisis' ko fix karne ke liye ek absurdly mehenga aur bizarre ritual suggest karo.
- **Dimensions <9:** `{'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #35 — `gemv2_core_20k_hot_seat_adult_15e8ec0863` [Overall 8.93/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `savage` (['savage', 'chaotic']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Predict which seemingly functional adult at this table will be the first to adopt a homestead lifestyle after one inconvenience.
- **HI (8/10):** बताएं कि इस टेबल पर कौन सा शांत दिखने वाला इंसान एक छोटी सी मुश्किल के बाद जंगल में जाकर बसने का फैसला करेगा।
- **Hinglish (9/10):** Batao ki is table par kaun sa shant dikhne wala insaan ek choti si mushkil ke baad jungle mein ja kar basne ka faisla karega.
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #36 — `gemv2_adult_relationship_5k_most_likely_to_adult_976f6949b5` [Overall 8.93/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to stay in character as 'the overly dramatic ex' for an entire round without breaking?
- **HI (9/10):** Kaun hai jo poore round tak 'the overly dramatic ex' ka role bina toote nibha sakta hai?
- **Hinglish (10/10):** Kaun hai jo poore round tak 'the overly dramatic ex' ka role bina toote nibha sakta hai?
- **Dimensions <9:** `{'relationship_relevance': 8, 'cultural_relevance': 8}` | **Adv Flags:** `['Forcing a player to stay in character for a whole round is annoying and kills the game pace']`

### #37 — `gemv2_adult_relationship_5k_rapid_fire_adult_7d60e56c64` [Overall 8.93/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `friendly_roasting` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Pitch a ridiculous 'product' to fix a perceived flaw in the player to your left. Then, that person must roast you back by explaining why that 'flaw' is actually their ultimate secret power.
- **HI (8/10):** Apne baayen baithe player ki kisi kami ko door karne ke liye koi bakwaas 'product' pitch karo. Phir, woh insaan aapko roast karega aur batayega ki kaise woh 'kami' darasal uska ultimate secret power hai.
- **Hinglish (9/10):** Apne baayen baithe player ki kisi kami ko door karne ke liye koi bakwaas 'product' pitch karo. Phir, woh insaan aapko roast karega aur batayega ki kaise woh 'kami' darasal uska ultimate secret power hai.
- **Dimensions <9:** `{'cultural_relevance': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #38 — `gemv2_core_20k_truth_or_dare_normal_be435a5e13` [Overall 8.87/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `reckless` (['reckless', 'mysterious']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** As a detective, interrogate everyone to find the pizza thief; all players must answer strictly in conspiracy theories.
- **HI (8/10):** डिटेक्टिव बनकर पिज्जा चोर को ढूंढें, जहाँ हर खिलाड़ी को सिर्फ 'कॉन्सपिरेसी थ्योरी' के अंदाज में जवाब देना होगा।
- **Hinglish (9/10):** Detective banke pizza thief ko dhundo, aur sab players ko sirf conspiracy theories ke format mein answers dene honge.
- **Dimensions <9:** `{'cultural_relevance': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #39 — `gemv2_core_20k_wrong_answers_only_teen_80e427ca50` [Overall 8.87/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `chaotic` (['chaotic', 'funny', 'savage']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Wrong answers only: Perform a dramatic, Oscar-worthy soap opera monologue while others whisper mundane grocery lists at you; if you laugh or break character, you become the 'grocer'.
- **HI (8/10):** Sirf galat jawab den: Ek Oscar-worthy soap opera monologue do jab baki log tumhare kaan mein grocery list bolenge; agar tum hase ya role se hate, toh tum 'grocer' ban jaoge.
- **Hinglish (9/10):** Sirf galat jawab den: Ek Oscar-worthy soap opera monologue perform karo jab baki log tumhare kaan mein grocery lists whisper karenge; agar tum hase, toh tum 'grocer' ban jaoge.
- **Dimensions <9:** `{'relationship_relevance': 8, 'cultural_relevance': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #40 — `gemv2_core_20k_truth_or_dare_adult_42fad6e569` [Overall 8.87/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** {player_name}, invent a 'life achievement' award for {target_name}, but the award must be for a flaw that you know they secretly enjoy having.
- **HI (8/10):** {player_name}, {target_name} के लिए एक 'लाइफ अचीवमेंट' अवार्ड बनाएं, लेकिन यह अवार्ड किसी ऐसी खामी के लिए होना चाहिए जिसका वे गुप्त रूप से आनंद लेते हैं।
- **Hinglish (10/10):** {player_name}, {target_name} ke liye ek 'life achievement' award invent karo, lekin yeh award us flaw ke liye hona chahiye jise woh secretly enjoy karte hain.
- **Dimensions <9:** `{'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #41 — `gemv2_core_20k_wrong_answers_only_adult_d16836b6a1` [Overall 8.87/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `funny` (['funny', 'savage']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Wrong answers only: Write a glowing LinkedIn recommendation for {player_name} describing their worst habit as a high-value, visionary executive leadership superpower.
- **HI (8/10):** Galat jawab dein: {player_name} ki sabse gandi aadat ko ek visionary executive leadership superpower batate huye, unke liye ek shandaar LinkedIn recommendation likhein.
- **Hinglish (10/10):** Wrong answers only: {player_name} ki sabse gandi aadat ko ek high-value visionary executive leadership superpower frame karte huye, unke liye ek killer LinkedIn recommendation likho.
- **Dimensions <9:** `{'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #42 — `gemv2_core_20k_hot_seat_adult_b1fbb6b181` [Overall 8.87/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `savage` (['savage', 'chaotic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Point out the player with enough chaotic audacity to walk into a store, return a visibly worn-out garment, and actually walk out with a full cash refund.
- **HI (8/10):** बताएं कि इस कमरे में वो कौन सा खिलाड़ी है जिसमें इतनी बेशर्म हिम्मत है कि वो फटे-पुराने कपड़े वापस करके स्टोर से पूरे पैसे रिफंड ले आए।
- **Hinglish (9/10):** Batao is room mein wo kaun sa khiladi hai jisme itni besharam himmat hai ki wo pehne hue kapde wapis karke store se poore paise refund le aaye.
- **Dimensions <9:** `{'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #43 — `gemv2_adult_relationship_5k_most_likely_to_adult_b11f2f611b` [Overall 8.87/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `romantic` (['romantic', 'chaotic']) | Concept: `unexpected_hypotheticals` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to survive a deserted island disaster with {partner_name} using only a toaster and glitter?
- **HI (9/10):** Kaun hai jo {partner_name} ke saath ek deserted island par sirf toaster aur glitter le kar survive kar jayega?
- **Hinglish (10/10):** Kaun hai jo {partner_name} ke saath ek deserted island par sirf toaster aur glitter le kar survive kar jayega?
- **Dimensions <9:** `{'cultural_relevance': 8, 'replayability': 8}` | **Adv Flags:** `['Random object prompts are a tired AI trope', 'lacks actual social tension']`

### #44 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_e7c93b1b44` [Overall 8.87/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `funny` (['funny', 'wholesome', 'chaotic']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Our 'signature' couple move that everyone else finds low-key disturbing is that we always...
- **HI (8/10):** हमारा वो 'सिग्नेचर' कपल मूव जिसे बाकी लोग थोड़ा अजीब और डरावना समझते हैं, वो ये है कि हम हमेशा...
- **Hinglish (10/10):** Hamara woh 'signature' couple move jise baaki log thoda ajeeb aur darawna samajhte hain, woh ye hai ki hum hamesha...
- **Dimensions <9:** `{'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #45 — `gemv2_core_20k_friendship_test_normal_f8489e13e8` [Overall 8.8/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `friendship_test` (`preference`) | `normal` | Mood: `funny` (['funny', 'chaotic']) | Concept: `friendship_test` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Which hilariously bad B-movie title perfectly describes the chaotic life of {player_name}?
- **HI (8/10):** {player_name} की अजीबोगरीब ज़िंदगी पर किस घटिया 'बी-ग्रेड' फिल्म का टाइटल सबसे फिट बैठता है?
- **Hinglish (9/10):** {player_name} ki ajeebogareeb zindagi par kis ghatiya 'B-grade' film ka title sabse fit baithta hai?
- **Dimensions <9:** `{'relationship_relevance': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #46 — `gemv2_core_20k_two_truths_and_a_lie_normal_99e526b439` [Overall 8.8/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `two_truths_and_a_lie` (`theme`) | `normal` | Mood: `mysterious` (['mysterious', 'chaotic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Confess to three 'midnight missions' from your past. Two are real attempts to solve a chaotic secret problem, and one is a fake story about a failed heist or adventure.
- **HI (8/10):** अतीत के तीन 'मिडनाइट मिशन' के बारे में बताएं। दो किसी सीक्रेट परेशानी को सुलझाने की असली कोशिशें हैं, और एक किसी नाकाम डकैती या एडवेंचर की मनगढ़ंत कहानी है।
- **Hinglish (9/10):** Ateet ke teen 'midnight mission' ke baare mein batao. Do kisi secret pareshani ko suljhane ki asli koshishein hain, aur ek kisi nakaam dacaiti ya adventure ki man-gadhant kahani hai.
- **Dimensions <9:** `{'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `["The concept of 'midnight missions' is too vague and sounds like a forced creative writing prompt.", "Players will likely struggle to come up with 'heists' that don't sound like bad fiction."]`

### #47 — `gemv2_core_20k_truth_or_dare_teen_7fcfe02429` [Overall 8.8/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Narrate a high-stakes, dramatic breakup between two random objects in this room using only passive-aggressive metaphors. The group must vote on which object is the 'toxic' partner.
- **HI (8/10):** कमरे की दो चीजों के बीच एक हाई-स्टेक ड्रामा वाला ब्रेकअप सीन सुनाओ, सिर्फ तंज भरे मेटाफर्स का इस्तेमाल करके। ग्रुप तय करेगा कि कौन सी चीज 'टॉक्सिक' पार्टनर है।
- **Hinglish (10/10):** Room ki do random objects ke beech ek high-stakes, dramatic breakup narrate karo, sirf passive-aggressive metaphors use karke. Group ko vote karna hai ki kaunsa object 'toxic' partner hai.
- **Dimensions <9:** `{'mood_accuracy': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #48 — `gemv2_core_20k_never_have_i_ever_teen_94838881de` [Overall 8.8/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `never_have_i_ever` (`statement`) | `teen` | Mood: `reckless` (['reckless', 'funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Never have I ever given a chaotic TED Talk; convince everyone that a random, useless object will lead to the apocalypse and draw a completely unhinged diagram to prove it.
- **HI (8/10):** मैंने कभी कोई अजीब सा TED टॉक नहीं दिया; सबको यकीन दिलाओ कि एक बेकार सी चीज़ दुनिया खत्म कर देगी और अपना पॉइंट साबित करने के लिए एक पागलों वाला डायग्राम बनाओ।
- **Hinglish (9/10):** Never have I ever koi chaotic TED talk nahi diya; sabko convince karo ki ek useless item duniya khatam kar degi aur apna point prove karne ke liye ek unhinged diagram banao.
- **Dimensions <9:** `{'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `['impractical_to_perform', 'too_much_effort_for_a_party_game', 'requires_props_and_drawing_skills']`

### #49 — `gemv2_core_20k_hot_seat_teen_6b3a23c872` [Overall 8.8/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `hot_seat` (`hot_seat`) | `teen` | Mood: `mysterious` (['mysterious', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Start a chain story where every sentence increases the absurdity of a failed secret mission.
- **HI (7/10):** एक कहानी शुरू करें जहाँ हर वाक्य एक असफल मिशन की बेतुकी बातों को बढ़ाता जाए।
- **Hinglish (10/10):** Ek chain story start karo jahan har sentence ek failed secret mission ki absurdity badhata jaye.
- **Dimensions <9:** `{'relationship_relevance': 8, 'cultural_relevance': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #50 — `gemv2_core_20k_five_second_rule_teen_a958308200` [Overall 8.8/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `five_second_rule` (`five_second`) | `teen` | Mood: `chaotic` (['chaotic', 'funny', 'mysterious']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (10/10):** Convince us that a totally harmless, cute animal is actually a high-level government spy plotting our downfall.
- **HI (7/10):** हमें यकीन दिलाएं कि एक बेहद मासूम और प्यारा जानवर असल में सरकार का एक खतरनाक जासूस है जो हमारे विनाश की साजिश रच रहा है।
- **Hinglish (9/10):** हमें यकीन दिलाओ कि कोई एक बहुत ही मासूम और प्यारा जानवर असल में सरकार का एक हाई-लेवल जासूस है जो हमारे खात्मे की साजिश रच रहा है।
- **Dimensions <9:** `{'game_compatibility': 8, 'cultural_relevance': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #51 — `gemv2_core_20k_wrong_answers_only_teen_32325c5a00` [Overall 8.8/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `chaotic` (['chaotic', 'funny', 'savage']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Wrong answers only: Act out a high-stakes, tear-jerking breakup scene over a cold slice of budget pizza, switching from 'over-the-top villain' to 'melodramatic Bollywood hero' every 30 seconds.
- **HI (8/10):** Sirf galat jawab den: Ek sasti pizza slice ko lekar dramatic breakup scene act karo, aur har 30 second mein 'over-the-top villain' se 'melodramatic Bollywood hero' mein badlo.
- **Hinglish (9/10):** Sirf galat jawab den: Ek sasti pizza slice ko lekar high-stakes breakup scene act karo, aur har 30 second mein 'over-the-top villain' se 'melodramatic Bollywood hero' mein switch karo.
- **Dimensions <9:** `{'relationship_relevance': 8, 'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #52 — `gemv2_core_20k_rapid_fire_adult_0d97f9ea9d` [Overall 8.8/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Perform a dramatic reading of a random text on your phone in the genre chosen by the group.
- **HI (9/10):** अपने फोन का एक रैंडम मैसेज ग्रुप द्वारा चुने गए ड्रामेटिक अंदाज़ में पढ़कर सुनाओ।
- **Hinglish (10/10):** Apne phone ka ek random message group dwara chune gaye dramatic andaaz mein padhkar sunao.
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'cultural_relevance': 8}` | **Adv Flags:** `None`

### #53 — `gemv2_adult_relationship_5k_truth_or_dare_adult_57955ebd12` [Overall 8.8/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (romantic_dares_kissing) | `truth_or_dare` (`dare`) | `adult` | Mood: `spicy` (['spicy', 'savage']) | Concept: `hidden_information` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** Write a scandalous question about your neighbor. Everyone answers anonymously. If a player guesses the author, the author reveals a secret.
- **HI (8/10):** अपने बगल वाले व्यक्ति के बारे में एक स्कैंडलस सवाल लिखें। सब गुमनाम रूप से उत्तर देंगे। लेखक पकड़े जाने पर एक सीक्रेट बताएगा।
- **Hinglish (10/10):** apne neighbor ke baare mein ek scandalous question likho. Sab anonymously answer karenge. Agar koi guess kar le ki kisne likha, toh writer ko secret reveal karna hoga.
- **Dimensions <9:** `{'age_suitability': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'localization_quality': 8, 'instruction_clarity': 8}` | **Adv Flags:** `['Logistically impossible to manage anonymous writing and guessing in a fast-paced party setting.']`

### #54 — `gemv2_adult_relationship_5k_truth_or_dare_adult_2fcb6b1275` [Overall 8.8/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (romantic_dares_kissing) | `truth_or_dare` (`dare`) | `adult` | Mood: `mysterious` (['mysterious', 'chaotic']) | Concept: `mystery_suspense` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Everyone gets a secret persona (The Tease, The Risk-Taker) to act out for three rounds. Guessing others correctly wins a dare.
- **HI (7/10):** हर किसी को एक सीक्रेट व्यक्तित्व (जैसे द टीज़, द रिस्क-टेकर) दिया जाएगा जिसे तीन राउंड तक निभाना है। सही अंदाज़ा लगाने पर ईनाम मिलेगा।
- **Hinglish (9/10):** sabko ek secret persona milega (jaise The Tease, The Risk-Taker) jo teen rounds tak act karna hai. Dusron ko correctly guess karne par dare reward milega.
- **Dimensions <9:** `{'relationship_relevance': 8, 'cultural_relevance': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #55 — `gemv2_adult_relationship_5k_most_likely_to_adult_4ef2bc209e` [Overall 8.8/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `creative_confessions` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who is most likely to gaslight the entire room into believing their most embarrassing 'near-death' disaster was actually a calculated, strategic genius move?
- **HI (9/10):** कौन अपनी सबसे शर्मनाक 'डिजास्टर' को बड़े कॉन्फिडेंस के साथ एक 'जीनियस मास्टरप्लान' बताकर सबको बेवकूफ बना सकता है?
- **Hinglish (9/10):** Kaun apni sabse embarrassing 'disaster' ko bade confidence ke saath ek 'genius masterplan' batakar sabko ullu bana sakta hai?
- **Dimensions <9:** `{'originality': 8, 'unpredictability': 8, 'replayability': 8}` | **Adv Flags:** `None`

### #56 — `gemv2_core_20k_most_likely_to_normal_b191f176cc` [Overall 8.73/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `most_likely_to` (`nomination`) | `normal` | Mood: `competitive` (['competitive', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who is most likely to be crowned the apocalypse leader solely because their lazy, chaotic habits are perfect for surviving the end of the world?
- **HI (8/10):** कौन कयामत के समय सबका लीडर इसलिए बन जाएगा क्योंकि उनकी आलसी और अजीब आदतें ही दुनिया बचाने के काम आएंगी?
- **Hinglish (9/10):** Kaun apocalypse mein sabka leader isliye ban jayega kyunki unki aalsi aur ajeeb aadatein hi duniya bachaane ke kaam aayengi?
- **Dimensions <9:** `{'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #57 — `gemv2_core_20k_this_or_that_normal_a94a0abdcf` [Overall 8.73/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `this_or_that` (`binary`) | `normal` | Mood: `funny` (['funny', 'chaotic']) | Concept: `acting_performances` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Recite a standard household safety warning label with the overwhelming emotional weight of a Shakespearean tragedy.
- **HI (7/10):** घर की किसी चेतावनी या सेफ्टी लेबल को शेक्सपियर के नाटक जितने भारी इमोशंस के साथ पढ़कर सुनाएं।
- **Hinglish (9/10):** Ghar ki safety warning label ko Shakespearean tragedy jitne dramatic emotions ke sath recite karo.
- **Dimensions <9:** `{'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 7}` | **Adv Flags:** `None`

### #58 — `gemv2_core_20k_truth_or_dare_teen_77a3d1458a` [Overall 8.73/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `reckless` (['reckless', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** Give a 'Ted Talk' on a topic you know nothing about, sounding as arrogant as possible. Incorporate buzzwords shouted by the group.
- **HI (8/10):** एक ऐसे टॉपिक पर 'टेड टॉक' दो जिसके बारे में तुम्हें कुछ नहीं पता, बहुत घमंड के साथ। ग्रुप द्वारा चिल्लाए गए शब्दों को बीच-बीच में जोड़ते जाओ।
- **Hinglish (9/10):** Ek 'Ted Talk' do kisi aise topic par jiske baare mein tumhe kuch nahi pata, jitna arrogant ho sako bano. Group dwara shout kiye gaye buzzwords ko sentence mein incorporate karo.
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'age_suitability': 8, 'relationship_relevance': 8, 'localization_quality': 8}` | **Adv Flags:** `None`

### #59 — `gemv2_core_20k_rapid_fire_adult_7a07b08f0f` [Overall 8.73/10 | Min 8.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `reckless` (['reckless', 'chaotic']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `5` | Contact: `none` | Revised: `1`
- **EN (9/10):** Convince the group of a totally fake, mortifying life event you never actually had, while holding dead-serious eye contact with your rival {target_name}.
- **HI (9/10):** ग्रुप को एक ऐसे पूरी तरह से नकली और शर्मनाक हादसे के बारे में बताओ जो तुम्हारे साथ कभी हुआ ही नहीं, और अपने जानी दुश्मन {target_name} से नजरें मिलाकर रखो।
- **Hinglish (10/10):** Group ko ek aise poori tarah se nakli aur sharmnaak haadse ke baare mein batao jo tumhare saath kabhi hua hi nahi, aur apne jaani dushman {target_name} se nazrein milakar rakho.
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'age_suitability': 8, 'cultural_relevance': 8, 'replayability': 8}` | **Adv Flags:** `None`

### #60 — `gemv2_core_20k_truth_or_dare_normal_e516898a4b` [Overall 8.67/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Put {target_name} on trial for a ridiculous 'crime' like wearing socks with sandals, while the lawyer defends them using only gibberish and intense interpretive dance.
- **HI (8/10):** {target_name} पर सैंडल के साथ मोजे पहनने जैसे किसी बेतुके जुर्म का मुकदमा चलाएं, जहाँ वकील सिर्फ बड़बड़ाकर और अजीब डांस करके बचाव करेगा।
- **Hinglish (9/10):** {target_name} par socks aur sandals pehenne jaise kisi funny crime ka trial karo, jahan lawyer sirf gibberish bolkar aur intense dance karke unhe bachayega.
- **Dimensions <9:** `{'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8, 'instruction_clarity': 8}` | **Adv Flags:** `None`

### #61 — `gemv2_core_20k_this_or_that_normal_7d90d6e48d` [Overall 8.67/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `this_or_that` (`binary`) | `normal` | Mood: `funny` (['funny', 'chaotic']) | Concept: `unexpected_hypotheticals` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Defend a completely indefensible, chaotic household habit to a panel of stern imaginary judges like a high-stakes infomercial pitchman.
- **HI (8/10):** एक एकदम अजीब और बेतुकी घरेलू आदत का, सख्त काल्पनिक जजों के सामने किसी टीवी सेल्समैन की तरह जोश में आकर बचाव करें।
- **Hinglish (9/10):** Ekdum ajeeb aur faltu si household habit ko stern imaginary judges ke samne aise defend karo jaise koi high-stakes infomercial pitchman ho.
- **Dimensions <9:** `{'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #62 — `gemv2_core_20k_this_or_that_normal_3425262515` [Overall 8.67/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `this_or_that` (`binary`) | `normal` | Mood: `funny` (['funny', 'icebreaker']) | Concept: `social_observations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Identify the exact mundane moment in a grocery store checkout lane that reveals someone's dark soul with true crime intensity.
- **HI (7/10):** ग्रोसरी स्टोर की लाइन में खड़े होने के उस आम पल को पहचानें जो किसी की छुपी हुई डार्क साइड दिखाता है।
- **Hinglish (9/10):** Grocery store checkout lane ke us aam moment ko identify karo jo kisi ki dark soul ko reveal karta hai.
- **Dimensions <9:** `{'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'localization_quality': 7, 'instruction_clarity': 8}` | **Adv Flags:** `['Too abstract', 'Requires too much setup for a quick laugh']`

### #63 — `gemv2_core_20k_truth_or_dare_teen_8ab7f1f676` [Overall 8.67/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `savage` (['savage', 'competitive']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Create a 'Most Likely To' list for everyone here, but every category must be a savage roast of their questionable social survival skills. The person with the most votes gets 30 seconds to defend their honor against the group's verdict.
- **HI (8/10):** सबके लिए एक 'सबसे ज्यादा संभावना किसकी है' वाली लिस्ट बनाओ, लेकिन हर कैटेगरी में उनकी अजीब सोशल आदतों का जमकर मजाक उड़ाना। जिसे सबसे ज्यादा वोट मिले, उसे 30 सेकंड में अपनी इज्जत बचाने के लिए सफाई देनी होगी।
- **Hinglish (10/10):** Sabke liye ek 'Most Likely To' list banao, lekin har category mein unki questionable social survival skills ka full-on roast hona chahiye. Jise sabse zyada votes milenge, usse 30 seconds mein apni 'reputation' defend karni hogi.
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `['Too much setup time', 'High risk of genuine social conflict', 'Boring list-making mechanic']`

### #64 — `gemv2_core_20k_truth_or_dare_adult_24cfc5f386` [Overall 8.67/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `spicy` (['spicy', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (10/10):** {player_name}, perform a one-minute monologue revealing the unfiltered, scandalous thoughts that actually ran through your head when you first met someone in this room.
- **HI (7/10):** {player_name}, एक मिनट का मोनोलॉग दें जिसमें आप उन अनफिल्टर्ड और स्कैंडलस विचारों को बयां करें जो इस कमरे में मौजूद किसी व्यक्ति से पहली बार मिलने पर आपके मन में आए थे।
- **Hinglish (9/10):** {player_name}, ek minute ka monologue do jisme tum un unfiltered aur scandalous thoughts ko bayan karo jo is room mein maujood kisi insaan se pehli baar milne par tumhare dimaag mein aaye the.
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'replayability': 8, 'localization_quality': 7}` | **Adv Flags:** `['High risk of genuine social fallout', 'Too much pressure on the individual', "Not fun for the rest of the group to watch someone struggle to be 'scandalous'"]`

### #65 — `gemv2_adult_relationship_5k_most_likely_to_adult_aa5af3a32e` [Overall 8.67/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `funny` (['funny', 'competitive']) | Concept: `improvisation` | Target: `PAIR` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to navigate a worst-case scenario date with {partner_name} using only words starting with a specific letter?
- **HI (9/10):** Kaun hai jo {partner_name} ke saath ek worst-case scenario date par sirf ek letter se shuru hone wale words use karega?
- **Hinglish (10/10):** Kaun hai jo {partner_name} ke saath ek worst-case scenario date par sirf ek letter se shuru hone wale words use karega?
- **Dimensions <9:** `{'entertainment_value': 8, 'mood_accuracy': 8, 'cultural_relevance': 8, 'replayability': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Constrained writing/speaking is a chore, not a party game']`

### #66 — `gemv2_adult_relationship_5k_rapid_fire_adult_314b238f6e` [Overall 8.67/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `chaotic` (['chaotic', 'savage']) | Concept: `creative_confessions` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Everyone writes a scandalous secret sin on a card. The group interrogates the author, who must defend it like a high-stakes lawyer. If the group calls your bluff, you must drop an even darker truth.
- **HI (8/10):** Sabhi log ek scandalous secret paap card par likho. Group author se sawaal-jawab karega, jise ek high-stakes lawyer ki tarah khud ko defend karna hoga. Agar group ne aapka bluff pakad liya, toh ek aur gehri sacchai batani hogi.
- **Hinglish (9/10):** Sabhi log ek scandalous secret paap card par likho. Group author se sawaal-jawab karega, jise ek high-stakes lawyer ki tarah khud ko defend karna hoga. Agar group ne aapka bluff pakad liya, toh ek aur gehri sacchai batani hogi.
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `["The requirement to reveal 'darker truths' creates high social pressure that ruins the fun for most groups.", "The 'lawyer' mechanic is too structured and kills the chaotic energy of a party.", "Feels like a generic AI-generated prompt for a 'truth' game."]`

### #67 — `gemv2_adult_relationship_5k_rapid_fire_adult_29c67c6141` [Overall 8.67/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `chaotic` (['chaotic', 'savage']) | Concept: `group_dilemmas` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** Vote on who is most likely to commit a petty crime. The person with the most votes must prove their innocence by confessing a real, worse crime.
- **HI (8/10):** Vote karo ki kaun chhota-mota jurm (petty crime) kar sakta hai. Jise sabse zyada votes milenge, use ek asli aur badi galti maan kar apni innocence sabit karni hogi.
- **Hinglish (9/10):** Vote karo ki kaun chhota-mota jurm (petty crime) kar sakta hai. Jise sabse zyada votes milenge, use ek asli aur badi galti maan kar apni innocence sabit karni hogi.
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'age_suitability': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'localization_quality': 8}` | **Adv Flags:** `["Confessing a 'real, worse crime' is a massive social overstep and not appropriate for a party game"]`

### #68 — `gemv2_core_20k_most_likely_to_normal_610309b9a2` [Overall 8.6/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `most_likely_to` (`nomination`) | `normal` | Mood: `wholesome` (['wholesome', 'funny']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Who is most likely to find a weird, random item in a hotel room and start questioning the previous guest's sanity?
- **HI (8/10):** कौन होटल के कमरे में कोई अजीब सी चीज़ ढूंढकर पिछले मेहमान की समझ पर सवाल उठाएगा?
- **Hinglish (9/10):** Kaun hotel room mein koi ajeeb si cheez dhoondh kar pichle guest ki sanity par sawal uthayega?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['boring', 'cliché', 'lacks punch']`

### #69 — `gemv2_core_20k_most_likely_to_normal_e7fad569df` [Overall 8.6/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `most_likely_to` (`nomination`) | `normal` | Mood: `wholesome` (['wholesome', 'romantic']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Who is most likely to have a super specific, unglamorous habit that their partner secretly loves?
- **HI (7/10):** किसकी कोई ऐसी अजीब और बिना स्टाइल वाली आदत है जिसे उनका पार्टनर अंदर ही अंदर पसंद करता है?
- **Hinglish (9/10):** Kaun apni ek ajeeb aur unglamorous habit ke liye jana jayega jo unke partner ko bahut pyaari lagti hai?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #70 — `gemv2_core_20k_would_you_rather_normal_3ab872ac31` [Overall 8.6/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `would_you_rather` (`dilemma`) | `normal` | Mood: `funny` (['funny', 'nostalgic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Would you rather narrate your entire life like a dramatic 90s soap opera or have a loud laugh track erupt every time you stutter or trip over your own words?
- **HI (8/10):** क्या आप अपनी पूरी जिंदगी को एक ड्रामेटिक 90s सोप ओपेरा की तरह सुनाना चाहेंगे या जब भी आप अपनी बातों में अटकें तो बैकग्राउंड में एक लाउड लाफ ट्रैक बजे?
- **Hinglish (10/10):** Kya aap apni puri life ko ek dramatic 90s soap opera ki tarah narrate karna chahenge ya jab bhi aap apni baaton mein atkein toh background mein ek loud laugh track baje?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #71 — `gemv2_core_20k_would_you_rather_normal_ba1412701c` [Overall 8.6/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `would_you_rather` (`dilemma`) | `normal` | Mood: `funny` (['funny', 'awkward']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Would you rather be stuck in a never-ending 3 AM grocery store run with {friend_name} or trapped in an awkward school reunion where everyone remembers your cringiest phase?
- **HI (8/10):** क्या आप {friend_name} के साथ 3 बजे वाली कभी न खत्म होने वाली ग्रोसरी ट्रिप में फंसना चाहेंगे या स्कूल के उस रियूनियन में जहां सबको आपका सबसे अजीब दौर याद हो?
- **Hinglish (10/10):** Kya aap {friend_name} ke saath 3 baje wali kabhi na khatam hone wali grocery trip mein fansna chahenge ya school ke us reunion mein jahan sabko aapka sabse ajeeb daur yaad ho?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'unpredictability': 7, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #72 — `gemv2_core_20k_hot_seat_adult_08ea3c5589` [Overall 8.6/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `deep` (['deep', 'mysterious']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Confess to the subtle, petty boundary you secretly established with a close friend that they are completely oblivious to.
- **HI (8/10):** उस छोटी सी सीमा को कबूल करें जो आपने चुपके से किसी दोस्त के लिए तय की है जिसके बारे में उन्हें खबर भी नहीं है।
- **Hinglish (9/10):** Us choti si boundary ko kabool karo jo aapne chupke se kisi dost ke liye set ki hai jiske bare mein unhe khabar bhi nahi hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too heavy for a party', 'Risk of actual conflict', 'Kills the mood']`

### #73 — `gemv2_core_20k_hot_seat_adult_dc09c7074f` [Overall 8.6/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `deep` (['deep', 'awkward']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Secretly write down the exact social scenario that makes your romantic partner physically cringe the hardest in public.
- **HI (8/10):** चुपके से लिखें कि कौन सी हरकत करने पर आपका पार्टनर पब्लिक में सबसे ज्यादा असहज महसूस करता है।
- **Hinglish (9/10):** Chupke se likho ki kaun si harkat karne par aapka partner public mein sabse zyada awkward feel karta hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too invasive', 'High risk of real-world relationship friction']`

### #74 — `gemv2_adult_relationship_5k_most_likely_to_adult_6abc3809d3` [Overall 8.6/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `quick_thinking` | Target: `PAIR` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to defend a minor flaw of {partner_name} like a dramatic, high-powered lawyer?
- **HI (9/10):** Kaun hai jo {partner_name} ki ek choti si kami ko ek high-powered lawyer ki tarah defend karega?
- **Hinglish (10/10):** Kaun hai jo {partner_name} ki ek chhoti si kami ko ek dramatic, high-powered lawyer ki tarah defend karega?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8}` | **Adv Flags:** `None`

### #75 — `gemv2_adult_relationship_5k_would_you_rather_adult_4f7a7fb14b` [Overall 8.6/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (bold_relationship_questions) | `would_you_rather` (`dilemma`) | `adult` | Mood: `savage` (['savage', 'deep']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Would you rather have a partner who is always brutally honest or a partner who tells small white lies to keep the peace?
- **HI (8/10):** क्या आप ऐसा पार्टनर चाहेंगे जो हमेशा कड़वा सच बोले या ऐसा पार्टनर जो शांति बनाए रखने के लिए छोटे सफेद झूठ बोले?
- **Hinglish (9/10):** Would you rather aisa partner chahenge jo hamesha brutally honest ho ya aisa jo shanti banaye rakhne ke liye jhooth bole?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'unpredictability': 7, 'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `['cliché', 'predictable', 'boring']`

### #76 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_d09dedc04c` [Overall 8.6/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `funny` (['funny', 'awkward']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** If we were caught in a scandalous secret rendezvous, I’d try to act casual by pretending I was just there to...
- **HI (8/10):** अगर हम किसी स्कैंडलस सीक्रेट मीटिंग में रंगे हाथों पकड़े जाते, तो मैं ये कहकर कूल बनने की कोशिश करता कि मैं तो बस वहाँ...
- **Hinglish (10/10):** Agar hum kisi scandalous secret meeting mein range haathon pakde jaate, toh main ye kehkar cool banne ki koshish karta ki main toh bas wahan...
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #77 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_87e84ef8a4` [Overall 8.6/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `funny` (['funny', 'competitive']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** If our team were a reality show cast, the reason we would get kicked off in episode one is because...
- **HI (8/10):** अगर हमारी टीम एक रियलिटी शो का कास्ट होती, तो पहले एपिसोड में बाहर होने की वजह ये होती कि...
- **Hinglish (9/10):** Agar hamari team ek reality show ka cast hoti, toh pehle episode mein bahar hone ki wajah ye hoti ki...
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #78 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_14e663f349` [Overall 8.6/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `romantic` (['romantic', 'wholesome']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** We know we are truly in sync because without speaking, we both know when it's time to...
- **HI (9/10):** हमें पता है कि हम वाकई में साथ हैं क्योंकि बिना बोले, हम दोनों जानते हैं कि अब कब...
- **Hinglish (10/10):** Hamein pata hai ki hum waqai mein saath hain kyunki bina bole, hum dono jaante hain ki ab kab...
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'unpredictability': 7, 'replayability': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #79 — `gemv2_core_20k_truth_or_dare_normal_ce8a174ff8` [Overall 8.53/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `reckless` (['reckless', 'chaotic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Start a story about a wild night out, switching genres whenever the bell rings, ending with an instructional manual for a blender.
- **HI (8/10):** एक पागलपन भरी रात की कहानी शुरू करें, और घंटी बजते ही जॉनर बदल दें, अंत में 'ब्लेंडर का इंस्ट्रक्शन मैनुअल' होना चाहिए।
- **Hinglish (9/10):** Ek wild night out ki story shuru karo, aur bell bajte hi genre change karo, ending blender ke instructional manual jaisi honi chahiye.
- **Dimensions <9:** `{'game_compatibility': 8, 'age_suitability': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too complex to follow', 'The blender instruction ending is random for the sake of being random']`

### #80 — `gemv2_core_20k_most_likely_to_normal_8f977ea0b2` [Overall 8.53/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `most_likely_to` (`nomination`) | `normal` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who is most likely to confidently walk into a black-tie gala wearing a pineapple as a 'high-fashion' accessory?
- **HI (8/10):** कौन पूरे आत्मविश्वास के साथ किसी बड़ी पार्टी में 'हाई-फैशन' एक्सेसरी के तौर पर हाथ में पाइनएप्पल लेकर पहुंच जाएगा?
- **Hinglish (9/10):** Kaun poore swag ke saath kisi bade event mein 'high-fashion' accessory ke taur par haath mein pineapple lekar pahunch jayega?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #81 — `gemv2_core_20k_would_you_rather_normal_a7ae945d78` [Overall 8.53/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `would_you_rather` (`dilemma`) | `normal` | Mood: `chaotic` (['chaotic', 'savage']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Would you rather perform a live, high-stakes demonstration of a talent you absolutely do not have or be forced to confess a hilariously petty professional regret?
- **HI (8/10):** क्या आप किसी ऐसी स्किल का लाइव प्रदर्शन करना चाहेंगे जो आपको बिल्कुल नहीं आती या किसी छोटे-मोटे प्रोफेशनल पछतावे को सबके सामने कबूल करना चाहेंगे?
- **Hinglish (10/10):** Kya aap kisi aisi skill ka live demonstration dena chahenge jo aapko bilkul nahi aati ya kisi chhote-mote professional pachhtawe ko sabke saamne confess karna chahenge?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['The talent demonstration is impractical for a party setting', 'The professional regret option is too dry and lacks the chaotic energy promised']`

### #82 — `gemv2_core_20k_friendship_test_normal_73a55e1ac7` [Overall 8.53/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `friendship_test` (`preference`) | `normal` | Mood: `funny` (['funny', 'icebreaker']) | Concept: `friendship_test` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who in this group is secretly a genius at a completely useless, bizarre talent nobody knows about?
- **HI (9/10):** इस ग्रुप में वो कौन है जो किसी एकदम फालतू और अजीब टैलेंट में छुपा रुस्तम है जिसके बारे में किसी को भनक तक नहीं है?
- **Hinglish (10/10):** Is group mein woh kaun hai jo kisi ekdum faltu aur ajeeb talent mein chupa rustam hai jiske baare mein kisi ko bhanak tak nahi hai?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'unpredictability': 7, 'replayability': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #83 — `gemv2_core_20k_wrong_answers_only_teen_df6fa5fa6f` [Overall 8.53/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `savage` (['savage', 'funny', 'mysterious']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Wrong answers only: Write a glowing LinkedIn-style recommendation for {target_name} highlighting their absolute worst habits, written in the tone of a posh, 19th-century chimney sweep.
- **HI (8/10):** Sirf galat jawab den: {target_name} ki sabse kharab aadaton ke liye ek LinkedIn-style recommendation likho, wo bhi ek posh 19th-century chimney sweep ki awaaz mein.
- **Hinglish (9/10):** Sirf galat jawab den: {target_name} ki sabse buri aadaton ke liye ek LinkedIn-style recommendation likho, ek posh 19th-century chimney sweep ke tone mein.
- **Dimensions <9:** `{'cultural_relevance': 7, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too much cognitive load for a party setting', 'Writing a LinkedIn-style recommendation is a chore, not a game', 'The chimney sweep persona is too niche and likely to fall flat']`

### #84 — `gemv2_core_20k_wrong_answers_only_teen_4e3108c640` [Overall 8.53/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `savage` (['savage', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Predict how each player will be 'canceled' in 2030, including a fake news headline for each.
- **HI (9/10):** Sirf galat jawab den: Predict karo ki 2030 mein kaun kaise 'cancel' hoga, aur har kisi ke liye ek fake news headline banao.
- **Hinglish (10/10):** Sirf galat jawab den: Predict karo ki 2030 mein har player kaise 'cancel' hoga, aur har kisi ke liye ek fake news headline banao.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'age_suitability': 8, 'unpredictability': 8, 'replayability': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too dark/mean-spirited for a general party', 'Predictable AI-style prompt']`

### #85 — `gemv2_core_20k_finish_the_sentence_teen_6187c3328c` [Overall 8.53/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `chaotic` (['chaotic', 'mysterious']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** The mysterious object found under the couch at our last party was clearly a...
- **HI (9/10):** पिछली पार्टी में सोफे के नीचे जो रहस्यमयी चीज़ मिली थी, वह पक्का...
- **Hinglish (10/10):** Pichli party mein sofa ke neeche jo rahasyamayi cheez mili thi, woh pakka...
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #86 — `gemv2_core_20k_truth_or_dare_adult_e4a77d8bd4` [Overall 8.53/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `spicy` (['spicy', 'deep']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** {couple_1_player_1} and {couple_1_player_2}: Write down your partner's biggest red flag and biggest hidden gem. Compare them to see if you truly see them.
- **HI (8/10):** {couple_1_player_1} और {couple_1_player_2}: अपने साथी का सबसे बड़ा रेड फ्लैग और सबसे बड़ा छिपा हुआ गुण लिखें। तुलना करके देखें कि क्या आप उन्हें वास्तव में पहचानते हैं।
- **Hinglish (10/10):** {couple_1_player_1} aur {couple_1_player_2}: Apne partner ka biggest red flag aur biggest hidden gem likho. Compare karke dekho ki kya tum sach mein unhe jaante ho.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Relationship therapy disguised as a game', 'Will cause actual arguments']`

### #87 — `gemv2_core_20k_truth_or_dare_adult_375d1f8d37` [Overall 8.53/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `deep` (['deep', 'spicy']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Confess one 'toxic' trait you consciously keep because you believe it protects you, and explain the price you pay for keeping it.
- **HI (8/10):** एक ऐसी 'टॉक्सिक' आदत स्वीकार करें जिसे आप जानबूझकर रखते हैं क्योंकि आपको लगता है कि यह आपकी रक्षा करती है, और इसे रखने की कीमत बताएं।
- **Hinglish (10/10):** Ek aisi 'toxic' trait confess karo jise tum consciously rakhte ho kyunki tumhe lagta hai ki woh tumhe protect karti hai, aur uski price batao.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8}` | **Adv Flags:** `['Too heavy/depressing', 'Not fun for a party']`

### #88 — `gemv2_core_20k_truth_or_dare_adult_c2fd8beaf3` [Overall 8.53/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `mysterious` (['mysterious', 'chaotic']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** A 'secret keeper' is chosen. Everyone writes a question; the keeper must choose one to answer truthfully for the room while others remain anonymous.
- **HI (8/10):** एक 'सीक्रेट कीपर' चुना जाता है। सब एक सवाल लिखते हैं; कीपर को एक चुनकर पूरे कमरे के सामने सच बोलना है जबकि बाकी लोगों की पहचान गुप्त रहेगी।
- **Hinglish (10/10):** Ek 'secret keeper' chuna jata hai. Sab ek question likhte hain; keeper ko ek chuna hai aur room ke liye sach bolna hai, jabki baaki anon rahenge.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #89 — `gemv2_core_20k_never_have_i_ever_adult_2758885b57` [Overall 8.53/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Never have I ever started a wild rumor about myself in my friend group just to see how fast the chaos would spread.
- **HI (8/10):** मैंने कभी अपने दोस्तों के बीच अपने बारे में एक अजीब अफवाह फैलाई है सिर्फ ये देखने के लिए कि कितनी जल्दी तमाशा होता है।
- **Hinglish (10/10):** Never have I ever apne friends group mein apne bare mein koi wild rumour failayi hai, just to see kitni jaldi chaos create hota hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #90 — `gemv2_core_20k_wrong_answers_only_adult_3c7c345343` [Overall 8.53/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `savage` (['savage', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Assign survival roles to players for a 'mild inconvenience apocalypse' based on their most useless personality traits.
- **HI (8/10):** Galat jawab dein: Ek 'mild inconvenience apocalypse' ke liye players ko survival roles dein, unki sabse useless personality trait ke basis par.
- **Hinglish (10/10):** Wrong answers only: Ek 'mild inconvenience apocalypse' ke liye players ko survival roles assign karo, unki sabse useless personality trait ke basis pe.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #91 — `gemv2_core_20k_wrong_answers_only_adult_bba97332f2` [Overall 8.53/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Predict where every player will be in five years, assuming their current most annoying habit becomes their full-time career.
- **HI (8/10):** Galat jawab dein: Predict karein ki 5 saal baad har player kahan hoga, agar unki aaj ki sabse annoying aadat unka full-time career ban jaye.
- **Hinglish (10/10):** Wrong answers only: Predict karo ki 5 saal baad har player kahan hoga, assuming ki unki aaj ki sabse annoying aadat unka full-time career ban jaye.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #92 — `gemv2_core_20k_rapid_fire_adult_b39ca5b393` [Overall 8.53/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `reckless` (['reckless', 'competitive']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `5` | Contact: `none` | Revised: `0`
- **EN (10/10):** Couples, text a secret confession about your partner to the group chat. If your partner catches you, you lose!
- **HI (9/10):** कपल्स, अपने पार्टनर के बारे में एक सीक्रेट बात ग्रुप चैट में टेक्स्ट करो। अगर तुम्हारा पार्टनर उसे पकड़ ले, तो तुम हार गए!
- **Hinglish (10/10):** Couples, apne partner ke baare mein ek secret baat group chat mein text karo. Agar tumhara partner use pakad le, toh tum haar gaye!
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7}` | **Adv Flags:** `['Requires phone usage which kills social flow', 'High potential for genuine relationship conflict rather than fun']`

### #93 — `gemv2_core_20k_hot_seat_adult_ee23f43e64` [Overall 8.53/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `savage` (['savage', 'awkward']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Expose the specific passive-aggressive texting 'crime'—like the single-word reply or the dreaded period—that proves someone is absolutely seething behind their screen.
- **HI (7/10):** उस पैसिव-एग्रेसिव टेक्स्टिंग हरकत को एक्सपोज करें, जैसे सिर्फ एक शब्द का रिप्लाई या फुल स्टॉप, जो साफ बताता है कि सामने वाला गुस्से में आग बबूला है।
- **Hinglish (9/10):** Us passive-aggressive texting harkat ko expose karo, jaise sirf ek word ka reply ya full-stop, jo saaf batata hai ki samne wala gusse mein aag baboola hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #94 — `gemv2_core_20k_hot_seat_adult_506d5fecdd` [Overall 8.53/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Smoothly recover from accidentally saying 'I love you' to a total stranger who handed you your takeout order.
- **HI (8/10):** गलती से किसी अजनबी को 'आई लव यू' बोलने के बाद उसे स्मार्ट तरीके से संभाल कर दिखाएं।
- **Hinglish (9/10):** Galti se kisi anjaan insaan ko 'I love you' bolne ke baad use smart tareeke se sambhal kar dikhao.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #95 — `gemv2_core_20k_hot_seat_adult_684bd87394` [Overall 8.53/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `savage` (['savage', 'awkward']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Choose one person in this room whose digital photo gallery you would least trust to handle your unlocked phone.
- **HI (8/10):** बताएं कि इस कमरे में किसका फोन आप कभी भी अनलॉक करके हाथ में नहीं छोड़ेंगे।
- **Hinglish (9/10):** Batao ki is room mein kiska phone aap kabhi bhi unlock karke haath mein nahi chhodoge.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #96 — `gemv2_core_20k_hot_seat_adult_719b7e4d47` [Overall 8.53/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `savage` (['savage', 'competitive']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Collaborate to list the three unspoken relationship red flags that your team collectively judges the hardest.
- **HI (8/10):** मिलकर उन तीन अनकही रिलेशनशिप रेड फ्लैग्स की सूची बनाएं जिन्हें आपकी टीम सबसे ज्यादा जज करती है।
- **Hinglish (9/10):** Milkar un teen ankahi relationship red flags ki list banao jinhe aapki team sabse zyada judge karti hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #97 — `gemv2_adult_relationship_5k_truth_or_dare_adult_e8b7f1afec` [Overall 8.53/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (romantic_dares_kissing) | `truth_or_dare` (`dare`) | `adult` | Mood: `competitive` (['competitive', 'romantic']) | Concept: `team_competitions` | Target: `COUPLE_VS_COUPLE` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Couples: hold a smoldering gaze for as long as you can while others roast you with spicy jokes. If you break eye contact first, you must perform a romantic, slow-motion dance.
- **HI (8/10):** जोड़ियां: एक-दूसरे को तब तक निहारें जब तक बाकी लोग आप पर तीखे जोक्स न कसें। अगर आपने नजरें हटाईं, तो आपको एक रोमांटिक, स्लो-मोशन डांस करना होगा।
- **Hinglish (9/10):** couples: ek-dusre ko tab tak ghooro jab tak baaki log tumpar spicy jokes na maarein. Agar tumne eye contact toda, toh tumhe ek romantic, slow-motion dance perform karna hoga.
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #98 — `gemv2_adult_relationship_5k_truth_or_dare_adult_e3894f7022` [Overall 8.53/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (romantic_dares_kissing) | `truth_or_dare` (`dare`) | `adult` | Mood: `spicy` (['spicy', 'reckless']) | Concept: `relationship_chemistry` | Target: `PAIR` | Intensity: `5` | Contact: `light` | Revised: `1`
- **EN (9/10):** Whisper a 'naughty' secret mission to {partner_name} that they must execute without the group catching on. If they get busted, you both take a double penalty.
- **HI (7/10):** {partner_name} के कान में एक 'शराबी' सीक्रेट मिशन बताएं जिसे उन्हें बिना किसी के जाने पूरा करना है। अगर वे पकड़े गए, तो आप दोनों को डबल पेनल्टी झेलनी होगी।
- **Hinglish (9/10):** {partner_name} ke kaan mein ek 'naughty' secret mission whisper karo jise unhe group ke bina notice kiye execute karna hai. Agar wo pakde gaye, toh tum dono ko double penalty leni hogi.
- **Dimensions <9:** `{'creativity': 8, 'originality': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'replayability': 8, 'localization_quality': 7}` | **Adv Flags:** `None`

### #99 — `gemv2_adult_relationship_5k_would_you_rather_adult_2a2708607f` [Overall 8.53/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (bold_relationship_questions) | `would_you_rather` (`dilemma`) | `adult` | Mood: `nostalgic` (['nostalgic', 'romantic']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Would you rather relive the awkward, electric sparks of your first date with {partner_name} or get a crystal-clear preview of exactly where you two will be in 20 years?
- **HI (8/10):** क्या आप {partner_name} के साथ अपनी पहली डेट की वो अजीब लेकिन जादुई यादें फिर से जीना चाहेंगे, या 20 साल बाद आप दोनों का भविष्य कैसा होगा, उसकी एक झलक देखना चाहेंगे?
- **Hinglish (9/10):** Would you rather {partner_name} ke saath apni pehli date ki woh awkward par electric yaadein phir se jeena chahenge, ya 20 saal baad aap dono ka bhavishya kaisa hoga, uski ek jhalak dekhna chahenge?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #100 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_041cd57b03` [Overall 8.53/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** The most elaborate lie I've told to get out of a social commitment I was dreading involved a...
- **HI (7/10):** किसी सोशल इवेंट से बचने के लिए जो सबसे बड़ी झूठ मैंने बोली, उसमें शामिल था एक...
- **Hinglish (8/10):** Kisi social event se bachne ke liye jo sabse badi jhoot maine boli, usme shamil tha ek...
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #101 — `gemv2_core_20k_truth_or_dare_teen_5a83e15d0c` [Overall 8.47/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Pitch a bizarre business idea designed to monetize your most embarrassing bad habit. The group acts as a panel of ruthless investors who must tear your business model to shreds.
- **HI (8/10):** एक ऐसा अजीब बिजनेस आइडिया बताओ जो तुम्हारी सबसे शर्मनाक आदत को कैश करने के लिए हो। बाकी लोग बेरहम इन्वेस्टर बनकर तुम्हारे बिजनेस मॉडल की धज्जियां उड़ाएंगे।
- **Hinglish (10/10):** Ek aisa bizarre business idea pitch karo jo sirf tumhari sabse embarrassing bad habit ko monetize karne ke liye ho. Group ruthless investors ban kar tumhare business model ko puri tarah tear apart karega.
- **Dimensions <9:** `{'entertainment_value': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #102 — `gemv2_core_20k_truth_or_dare_teen_7f27e41a7f` [Overall 8.47/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `savage` (['savage', 'reckless']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Predict exactly where {player_name} will be in five years, focusing entirely on their worst current habits. The target must either own the prediction or argue why they’ll be even more chaotic.
- **HI (8/10):** भविष्यवाणी करो कि 5 साल बाद {player_name} कहाँ होंगे, उनकी सबसे खराब आदतों को ध्यान में रखते हुए। टारगेट को या तो इसे मानना होगा या साबित करना होगा कि वो इससे भी ज्यादा तबाही मचाएंगे।
- **Hinglish (10/10):** Predict karo ki 5 saal mein {player_name} kahan honge, unki sabse kharab current habits ko focus karke. Target ko ya toh ye prediction accept karni hogi ya argue karna hoga ki wo isse bhi zyada chaotic honge.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `['Too mean-spirited', 'Predictable outcome', 'Lacks actual gameplay mechanics']`

### #103 — `gemv2_core_20k_hot_seat_teen_bc492fd897` [Overall 8.47/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `hot_seat` (`hot_seat`) | `teen` | Mood: `mysterious` (['mysterious', 'competitive']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Claim to have a bizarre, highly specific talent, while one person in the group is secretly bluffing about theirs.
- **HI (8/10):** कोई अजीब सा और अनोखा हुनर होने का दावा करें, जबकि समूह में कोई एक व्यक्ति अपने हुनर के बारे में झूठ बोल रहा है।
- **Hinglish (9/10):** Koi bahut hi ajeeb aur specific talent hone ka claim karo, jabki group mein ek banda apne talent ke baare mein jhooth bol raha hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['The mechanics are too complex for a party setting', 'Requires too much setup and secret coordination', 'Lacks immediate payoff']`

### #104 — `gemv2_core_20k_wrong_answers_only_adult_f357c654ec` [Overall 8.47/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `funny` (['funny', 'savage']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: {couple_1_player_1} and {couple_1_player_2}, explain why being completely incompetent at handling a household emergency is actually a 'minimalist lifestyle' choice.
- **HI (8/10):** Galat jawab dein: {couple_1_player_1} aur {couple_1_player_2}, bataiye ki ghar ki emergency handle na kar paana ek 'minimalist lifestyle' ka decision kaise hai.
- **Hinglish (10/10):** Wrong answers only: {couple_1_player_1} aur {couple_1_player_2}, justify karo ki ghar ki emergency handle na kar paana actually ek 'minimalist lifestyle' choice kaise hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too specific to couples', 'Requires too much setup', 'Not funny enough for the effort']`

### #105 — `gemv2_core_20k_wrong_answers_only_adult_294152570f` [Overall 8.47/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Pitch a conspiracy theory explaining why {player_name} is actually a government experiment gone wrong, using items in this room as evidence.
- **HI (8/10):** Galat jawab dein: Ek conspiracy theory batayein ki {player_name} actually ek government experiment hain, aur is kamre ki cheezon ko evidence ki tarah use karein.
- **Hinglish (10/10):** Wrong answers only: Ek conspiracy theory pitch karo ki {player_name} actually ek failed government experiment hain, aur room mein padi cheezon ko as evidence use karo.
- **Dimensions <9:** `{'entertainment_value': 8, 'originality': 8, 'mood_accuracy': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #106 — `gemv2_core_20k_wrong_answers_only_adult_1c90e931eb` [Overall 8.47/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `funny` (['funny', 'savage']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Re-enact a recent conversation between {player_name} and {target_name} using only overly formal Victorian-era insults.
- **HI (8/10):** Galat jawab dein: {player_name} aur {target_name} ke beech hui recent baat-cheet ko Victorian-era ke formal insults use karke re-enact karein.
- **Hinglish (10/10):** Wrong answers only: {player_name} aur {target_name} ke beech hui recent conversation ko Victorian-era ke overly formal insults use karke re-enact karo.
- **Dimensions <9:** `{'entertainment_value': 8, 'originality': 8, 'mood_accuracy': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #107 — `gemv2_core_20k_rapid_fire_adult_e2c98006b1` [Overall 8.47/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `competitive` (['competitive', 'savage']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Gossip columnist {player_name}, invent a wild tabloid scandal about {target_name} using three random words. {target_name}, you must defend your honor by confirming it is 100% true!
- **HI (9/10):** गॉसिप कॉलमनिस्ट {player_name}, तीन रैंडम शब्दों का इस्तेमाल करके {target_name} के बारे में कोई चटपटा स्कैंडल बनाओ। {target_name}, तुम्हें पूरी बेशर्मी से इसे 100% सच साबित करना होगा!
- **Hinglish (10/10):** Gossip columnist {player_name}, teen random words ka use karke {target_name} ke baare mein koi chatpata scandal banao. {target_name}, tumhe poori besharmi se ise 100% sach saabit karna hoga!
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'unpredictability': 8, 'replayability': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #108 — `gemv2_core_20k_rapid_fire_adult_1623d5b298` [Overall 8.47/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `reckless` (['reckless', 'romantic', 'funny']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Describe your partner's childhood as if you were there. The most absurd fictional story wins!
- **HI (8/10):** अपने पार्टनर का बचपन ऐसे बताओ मानो तुम वहां थे। जो सबसे अजीब मनगढ़ंत कहानी सुनाएगा, वो जीतेगा!
- **Hinglish (7/10):** Apne partner ka bachpan aise batao maano tum wahan the. Jo sabse ajeeb manghadant kahani sunayega, woh jeetega!
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #109 — `gemv2_core_20k_hot_seat_adult_ee050e2fc6` [Overall 8.47/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `savage` (['savage', 'awkward']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (8/10):** Identify which player's Spotify Wrapped history is so deeply cursed that its public reveal would result in immediate social ostracization from this group.
- **HI (8/10):** बताएं कि किस खिलाड़ी की Spotify Wrapped हिस्ट्री इतनी ज्यादा अजीब है कि सबके सामने आते ही उसे इस ग्रुप से हमेशा के लिए बाहर कर दिया जाएगा।
- **Hinglish (9/10):** Batao kiska Spotify Wrapped history itna zyada cursed hai ki sabke saamne aate hi use is group se hamesha ke liye bahar nikal diya jayega.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #110 — `gemv2_core_20k_hot_seat_adult_0d3442c29a` [Overall 8.47/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `savage` (['savage', 'awkward']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Analyze the underlying psychological defense mechanism behind why certain people feel the need to reply 'this' to every opinion.
- **HI (7/10):** उस मनोवैज्ञानिक कारण का विश्लेषण करें कि क्यों कुछ लोग हर बात पर सिर्फ 'दिस' (this) लिखकर कमेंट करते हैं।
- **Hinglish (9/10):** Us psychological reason ka analysis karo ki kyun kuch log har baat par sirf 'this' likhkar comment karte hain.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `['Sounds like a Reddit thread', 'Pretentious', 'Not a fun party prompt']`

### #111 — `gemv2_adult_relationship_5k_rapid_fire_adult_a9ffac3a12` [Overall 8.47/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `mysterious` (['mysterious', 'chaotic']) | Concept: `hidden_information` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** One person is the 'mole' who knows who is crushing on whom. The mole can force two people to switch seats whenever they talk about their secret crush.
- **HI (8/10):** Ek insaan 'mole' hai jo jaanta hai ki kaun kisko pasand karta hai. Mole jab chahe tab do logon ko seat switch karne par majboor kar sakta hai.
- **Hinglish (9/10):** Ek insaan 'mole' hai jo jaanta hai ki kaun kisko pasand karta hai. Mole jab chahe tab do logon ko seat switch karne par majboor kar sakta hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'age_suitability': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Forcing people to talk about crushes is high-school level awkwardness that ruins the party vibe']`

### #112 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_c2af41e830` [Overall 8.47/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `romantic` (['romantic', 'funny']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** If our relationship were a low-budget indie film, the climactic scene where we finally confess our love would be ruined by...
- **HI (8/10):** अगर हमारा रिश्ता एक लो-बजट इंडी फिल्म होती, तो वो क्लाइमैक्स सीन जहाँ हम प्यार का इज़हार करते, वो बर्बाद हो जाता...
- **Hinglish (10/10):** Agar hamara rishta ek low-budget indie film hoti, toh woh climax scene jahan hum pyaar ka izhaar karte, woh barbaad ho jata...
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #113 — `gemv2_core_20k_truth_or_dare_normal_1e26b14544` [Overall 8.4/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Convince the group you have a secret nonsensical language by translating a random sentence provided by them on the spot.
- **HI (8/10):** ग्रुप को यकीन दिलाएं कि आप दोनों की एक सीक्रेट भाषा है, और ग्रुप द्वारा दिए गए किसी रैंडम वाक्य का तुरंत अनुवाद करें।
- **Hinglish (9/10):** Group ko convince karo ki tum dono ki ek secret nonsensical language hai, aur unke diye gaye random sentence ka on the spot translation karo.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #114 — `gemv2_core_20k_most_likely_to_normal_460fd7549a` [Overall 8.4/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `most_likely_to` (`nomination`) | `normal` | Mood: `funny` (['funny', 'competitive']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who is most likely to pitch a completely disastrous business idea that sounds so professional that investors might actually sign a check?
- **HI (9/10):** कौन एक बिल्कुल बकवास बिजनेस आईडिया को इतने प्रोफेशनल तरीके से बेचेगा कि इन्वेस्टर गलती से चेक पर साइन भी कर दें?
- **Hinglish (9/10):** Kaun ek totally bakwaas business idea ko itne professional tarike se bechega ki investors galti se check par sign bhi kar dein?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 7, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #115 — `gemv2_core_20k_would_you_rather_normal_127adaf4a3` [Overall 8.4/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `would_you_rather` (`dilemma`) | `normal` | Mood: `deep` (['deep', 'nostalgic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Would you rather barter for your drinks using only embarrassing childhood stories or use your deepest, darkest secrets as currency?
- **HI (7/10):** क्या आप अपनी ड्रिंक्स के लिए बचपन की शर्मनाक कहानियों से मोलभाव करेंगे या अपने सबसे गहरे राज का इस्तेमाल करेंगे?
- **Hinglish (10/10):** Kya aap apni drinks ke liye childhood ki embarrassing stories se barter karna chahenge, ya apne sabse deep aur dark secrets ko currency ki tarah use karenge?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'game_compatibility': 8, 'age_suitability': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 7}` | **Adv Flags:** `['too heavy for a casual party', 'awkward social pressure']`

### #116 — `gemv2_core_20k_friendship_test_normal_49ca9070ef` [Overall 8.4/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `friendship_test` (`preference`) | `normal` | Mood: `funny` (['funny', 'chaotic']) | Concept: `friendship_test` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** If {player_name} found a haunted household item, what is the most ridiculous way they would react?
- **HI (9/10):** अगर {player_name} को कोई भूतिया चीज़ मिल जाए, तो वो उसे हैंडल करने का सबसे वाहियात तरीका क्या अपनाएंगे?
- **Hinglish (9/10):** Agar {player_name} ko koi bhootia cheez mil jaye, toh woh use handle karne ka sabse vahiyat tareeka kya apnayenge?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'social_interaction_potential': 8, 'replayability': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #117 — `gemv2_core_20k_two_truths_and_a_lie_normal_066e635393` [Overall 8.4/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `two_truths_and_a_lie` (`theme`) | `normal` | Mood: `mysterious` (['mysterious', 'icebreaker']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Recount three urban legends you heard growing up. Two are real brushes with hometown myths, one is a total invention you made up just to sound interesting and mysterious.
- **HI (8/10):** अपने कस्बे की तीन सुनी-सुनाई कहानियों के बारे में बताएं। दो सच में सुनी हुई किस्से हैं, और एक पूरी तरह से आपका बनाया हुआ झूठ ताकि आप दिलचस्प और रहस्यमयी लग सकें।
- **Hinglish (9/10):** Apne kasbe ki teen suni-sunai kahaniyon ke baare mein batao. Do sach mein suni hui kisse hain, aur ek poori tarah se tumhara banaya hua jhoot taaki tum interesting aur mysterious lag sako.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #118 — `gemv2_core_20k_two_truths_and_a_lie_normal_dfd77576a8` [Overall 8.4/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `two_truths_and_a_lie` (`theme`) | `normal` | Mood: `mysterious` (['mysterious', 'deep']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** Share three moral quandaries from your past. Two are real dilemmas you faced, one is a hypothetical scenario you made up to test everyone's ethics.
- **HI (7/10):** अपने अतीत की तीन नैतिक उलझनें बताएं। दो सच में आपने फेस की थीं, और एक मनगढ़ंत स्थिति है जो आपने सबके एथिक्स टेस्ट करने के लिए बनाई है।
- **Hinglish (8/10):** Apne ateet ki teen naitik uljhanein batao. Do sach mein tumne face ki thin, aur ek man-gadhant sthiti hai jo tumne sabke ethics test karne ke liye banai hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `['Moral quandaries kill the party mood instantly.', 'Too heavy and argumentative for a game.']`

### #119 — `gemv2_core_20k_two_truths_and_a_lie_normal_8c0ea2084d` [Overall 8.4/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `two_truths_and_a_lie` (`theme`) | `normal` | Mood: `icebreaker` (['icebreaker', 'funny']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Describe three 'unspoken rules' from your first friend group. Two were actual codes of conduct, one is a rule you invented right now to see if the room would fall for it.
- **HI (8/10):** अपने दोस्तों के पहले ग्रुप के तीन 'अनस्पोकन रूल्स' बताएं। दो सच में नियम थे, और एक वो जो आपने अभी बस ये देखने के लिए बनाया कि लोग यकीन करेंगे या नहीं।
- **Hinglish (9/10):** Apne doston ke pehle group ke teen 'unspoken rules' batao. Do sach mein niyam the, aur ek woh jo tumne abhi bas ye dekhne ke liye banaya ki log yakeen karenge ya nahi.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `["The prompt explicitly tells the player to invent a rule 'right now', which ruins the game's premise of guessing based on history.", 'It feels like a corporate icebreaker rather than a fun party game.']`

### #120 — `gemv2_core_20k_truth_or_dare_adult_cf1d86cd82` [Overall 8.4/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `deep` (['deep', 'nostalgic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Write a regret obituary for a version of yourself that no longer exists, describing one specific quality or habit you killed off to become who you are now.
- **HI (8/10):** अपने उस पुराने रूप के लिए एक 'दुखद श्रद्धांजलि' लिखें जो अब खत्म हो चुका है। बताएं कि आपने खुद को बेहतर बनाने के लिए कौन सी आदत या खूबी को मार दिया है।
- **Hinglish (10/10):** Apne purane version ke liye ek 'regret obituary' likho jo ab khatam ho gaya hai. Woh kaunsi aadat ya quality thi jo aapne khud ko change karne ke liye maar di?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 7, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too heavy and introspective for a party setting', 'Sounds like a creative writing prompt rather than a game']`

### #121 — `gemv2_core_20k_truth_or_dare_adult_6d810913ff` [Overall 8.4/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `spicy` (['spicy', 'deep']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** {couple_1_player_1} and {couple_1_player_2}: Silently write down the one invisible barrier you feel in your relationship, then swap and debate if it is protective or restrictive.
- **HI (8/10):** {couple_1_player_1} और {couple_1_player_2}: चुपचाप लिखें कि आपके रिश्ते में वह कौन सी अदृश्य दीवार है जिसे आप महसूस करते हैं, फिर उसे एक्सचेंज करें और चर्चा करें कि क्या यह सुरक्षा है या रुकावट।
- **Hinglish (10/10):** {couple_1_player_1} aur {couple_1_player_2}: Chupchap likho ki tumhare relation mein kaunsi invisible wall hai, phir swap karo aur discuss karo ki kya yeh protective hai ya restrictive.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8}` | **Adv Flags:** `['Writing and debating relationship barriers is a recipe for a fight, not a party', 'Too invasive for a group setting']`

### #122 — `gemv2_core_20k_hot_seat_adult_5c5a808df3` [Overall 8.4/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `savage` (['savage', 'competitive']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Argue why the mundane neighborhood group chat you secretly mute is actually the most toxic reality show running.
- **HI (8/10):** बहस करें कि कैसे आपका म्यूट किया हुआ नेबरहुड ग्रुप चैट असल में सबसे टॉक्सिक रियलिटी शो है।
- **Hinglish (9/10):** Bahas karo ki kaise aapka mute kiya hua neighborhood group chat asal mein sabse toxic reality show hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too niche', 'Not everyone is in a neighborhood group chat', 'Boring topic']`

### #123 — `gemv2_core_20k_hot_seat_adult_409ff401af` [Overall 8.4/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `deep` (['deep', 'romantic']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Pinpoint the precise argument you and your partner had that was so absurd it transitioned from shouting to laughter.
- **HI (8/10):** उस बहस को याद करें जो इतनी अजीब थी कि वो चिल्लाने से शुरू होकर हंसी-मजाक पर खत्म हुई।
- **Hinglish (9/10):** Us bahas ko yaad karo jo itni ajeeb thi ki wo chillane se shuru ho kar hansi-mazak par khatam hui.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #124 — `gemv2_adult_relationship_5k_most_likely_to_adult_7bd3aa2183` [Overall 8.4/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `mysterious` (['mysterious', 'romantic']) | Concept: `mystery_suspense` | Target: `COUPLE_VS_COUPLE` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to hide a relationship quirk that the group has to guess through clever questioning?
- **HI (9/10):** Kaun hai jo apni relationship ka ek ajeeb quirk chhupa raha hai jise group questions pooch kar guess karega?
- **Hinglish (10/10):** Kaun hai jo apni relationship ka ek weird quirk chhupa raha hai jise group clever questions pooch kar guess karega?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too much setup for a party game']`

### #125 — `gemv2_adult_relationship_5k_rapid_fire_adult_69d75105f6` [Overall 8.4/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `romantic` (['romantic', 'wholesome']) | Concept: `couple_competitions` | Target: `COUPLE_VS_COUPLE` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** {couple_1_player_1} and {couple_1_player_2}, staring contest while whispering what you love about each other. Distraction cards make you switch to nonsense topics.
- **HI (8/10):** {couple_1_player_1} aur {couple_1_player_2}, staring contest karo aur ek dusre ke baare mein achi baatein bolo. Distraction cards aane par nonsense topics par baat karo.
- **Hinglish (9/10):** {couple_1_player_1} aur {couple_1_player_2}, staring contest karo aur ek dusre ke baare mein achi baatein bolo. Distraction cards aane par nonsense topics par baat karo.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8}` | **Adv Flags:** `['Staring contests are inherently awkward and not fun for the participants or the audience']`

### #126 — `gemv2_adult_relationship_5k_would_you_rather_adult_7712d55582` [Overall 8.4/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `adult_relationship_5k` (bold_relationship_questions) | `would_you_rather` (`dilemma`) | `adult` | Mood: `reckless` (['reckless', 'savage', 'funny']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Would you rather have your partner become your strict boss at work for a month, or have them be your personal assistant who has to follow your every ridiculous demand?
- **HI (8/10):** क्या आप चाहेंगे कि आपका पार्टनर एक महीने के लिए आपका सख्त बॉस बन जाए, या फिर वो आपका पर्सनल असिस्टेंट बने जिसे आपकी हर अजीबोगरीब डिमांड पूरी करनी पड़े?
- **Hinglish (9/10):** Would you rather chahenge ki aapka partner ek mahine ke liye aapka sakht boss ban jaaye, ya phir woh aapka personal assistant bane jise aapki har ajeebogareeb demand poori karni pade?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'unpredictability': 7, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #127 — `gemv2_core_20k_this_or_that_normal_8a320bf556` [Overall 8.33/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `this_or_that` (`binary`) | `normal` | Mood: `competitive` (['competitive', 'funny']) | Concept: `bluffing` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Convince the group that you possess an intensely niche, completely useless superpower involving common kitchen appliances.
- **HI (8/10):** ग्रुप को यकीन दिलाएं कि आपके पास किचन के सामानों से जुड़ी कोई बहुत ही अजीब और पूरी तरह से बेकार सुपरपावर है।
- **Hinglish (9/10):** Group ko convince karo ki tumhare paas kitchen appliances se judi ekdum niche aur useless superpower hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #128 — `gemv2_core_20k_two_truths_and_a_lie_normal_7e9ab7f894` [Overall 8.33/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `two_truths_and_a_lie` (`theme`) | `normal` | Mood: `nostalgic` (['nostalgic', 'awkward']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Act out three 'firsts' from your adolescence. Two are genuine memories, one is a reimagined failure you desperately wanted to turn into a success.
- **HI (7/10):** अपनी किशोरावस्था की तीन 'पहली बार' की घटनाओं को एक्टिंग करके दिखाएं। दो सच्ची यादें हैं, और एक वह विफलता है जिसे आप जीत में बदलना चाहते थे।
- **Hinglish (8/10):** Apni kishoravastha ki teen 'pehli baar' ki ghatnaon ko acting karke dikhao. Do sacchi yaadein hain, aur ek woh vifalta hai jise tum jeet mein badalna chahte the.
- **Dimensions <9:** `{'entertainment_value': 8, 'originality': 8, 'mood_accuracy': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `["Asking people to 'act out' failures is a recipe for extreme social anxiety and cringe.", 'Not suitable for a casual party.']`

### #129 — `gemv2_core_20k_two_truths_and_a_lie_normal_5b39431589` [Overall 8.33/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `two_truths_and_a_lie` (`theme`) | `normal` | Mood: `icebreaker` (['icebreaker', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Recall three 'fashion tragedies' from your past. Two are honest mistakes, one is a deliberate lie about a style choice to hide a deeper embarrassment.
- **HI (8/10):** अपने अतीत की तीन 'फैशन गलतियों' को याद करें। दो सच में गलतियां थीं, और एक फैशन चॉइस का झूठ ताकि आप अपनी असली शर्मिंदगी छुपा सकें।
- **Hinglish (9/10):** Apne ateet ki teen 'fashion galtiyon' ko yaad karo. Do sach mein galtiyan thin, aur ek fashion choice ka jhoot taaki tum apni asli sharmindagi chupa sako.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #130 — `gemv2_core_20k_wrong_answers_only_teen_edc43bcdac` [Overall 8.33/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `mysterious` (['mysterious', 'savage']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: You are a secret mole ruining a house of cards; use specific sabotage phrases like 'this architecture is questionable' to signal your progress.
- **HI (8/10):** Sirf galat jawab den: Tum ek mole ho jo house of cards bigaad rahe ho; 'this architecture is questionable' jaisi lines bolkar progress signal karo.
- **Hinglish (10/10):** Sirf galat jawab den: Tum ek mole ho jo house of cards bigaad rahe ho; sabotage phrases jaise 'this architecture is questionable' bolkar apni progress signal karo.
- **Dimensions <9:** `{'entertainment_value': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Requires building a house of cards which is too slow for a party game']`

### #131 — `gemv2_core_20k_truth_or_dare_adult_8621350c8f` [Overall 8.33/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `spicy` (['spicy', 'awkward']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (10/10):** {player_name}, if you could use a memory-wipe service, which trait of {target_name} would you pay a fortune to keep forever, and which one would you pay to delete from your mind?
- **HI (9/10):** {player_name}, अगर आपको यादें मिटाने वाली कोई सर्विस मिले, तो आप {target_name} की कौन सी खूबी हमेशा के लिए संभाल कर रखना चाहेंगे, और कौन सी अपने दिमाग से डिलीट करना चाहेंगे?
- **Hinglish (10/10):** {player_name}, agar tumhe memory-wipe service mile, toh tum {target_name} ki kaunsi trait hamesha ke liye sambhal kar rakhna chahoge, aur kaunsi apne dimaag se delete karna chahoge?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #132 — `gemv2_core_20k_truth_or_dare_adult_8ec8e02d34` [Overall 8.33/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `competitive` (['competitive', 'funny']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Build the 'perfect profile' of a person everyone would fall in love with, then argue why that person would actually be impossible to date.
- **HI (8/10):** एक ऐसे व्यक्ति की 'परफेक्ट प्रोफाइल' बनाएं जिससे हर कोई प्यार कर बैठे, फिर बहस करें कि उस व्यक्ति को डेट करना वास्तव में क्यों नामुमकिन होगा।
- **Hinglish (10/10):** Ek aise insaan ki 'perfect profile' banao jisse har koi pyaar kar baithe, phir debate karo ki us insaan ko date karna kyun impossible hoga.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #133 — `gemv2_core_20k_wrong_answers_only_adult_ad17b92e6f` [Overall 8.33/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `funny` (['funny', 'awkward']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (10/10):** Wrong answers only: {player_name}, you are a ruthless HR investigator interrogating {target_name} about an office 'incident' that was clearly a legendary, chaotic bender.
- **HI (8/10):** Galat jawab dein: {player_name}, aap ek ruthless HR investigator hain jo {target_name} se us office 'incident' ke baare mein pooch-taach kar rahe hain, jo actually mein ek legendary, chaotic bender tha.
- **Hinglish (10/10):** Wrong answers only: {player_name}, tum ek ruthless HR investigator ho jo {target_name} ko us office 'incident' ke baare mein grill kar rahe ho, jo actually mein ek legendary, chaotic bender tha.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'age_suitability': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #134 — `gemv2_core_20k_wrong_answers_only_adult_7693008852` [Overall 8.33/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Debate which 'unpopular hygiene opinion' is actually a major red flag for humanity, using only buzzwords.
- **HI (8/10):** Galat jawab dein: Debate karein ki kaunsi 'unpopular hygiene opinion' insaniyat ke liye bada red flag hai, sirf fancy buzzwords use karke.
- **Hinglish (10/10):** Wrong answers only: Debate karo ki kaunsi 'unpopular hygiene opinion' actually humanity ke liye ek major red flag hai, sirf fancy buzzwords use karke.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Hygiene topics can be gross rather than funny', 'Buzzword-only constraint is restrictive']`

### #135 — `gemv2_core_20k_wrong_answers_only_adult_c28c8f8ba0` [Overall 8.33/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `funny` (['funny', 'mysterious']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Construct a crime scene narrative about the 'disappearance of a good mood' using random objects found in {player_name}'s room.
- **HI (8/10):** Galat jawab dein: 'Disappearance of a good mood' ke baare mein ek crime scene story banayein, {player_name} ke room mein padi random cheezon ko use karke.
- **Hinglish (10/10):** Wrong answers only: Ek crime scene narrative build karo 'disappearance of a good mood' ke baare mein, {player_name} ke room mein padi random objects ko use karke.
- **Dimensions <9:** `{'entertainment_value': 8, 'originality': 8, 'mood_accuracy': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too abstract', "Requires searching through someone's room which is invasive"]`

### #136 — `gemv2_core_20k_wrong_answers_only_adult_29ff3f9a0b` [Overall 8.33/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `funny` (['funny', 'awkward']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Simulate a breakup between {player_name} and {target_name} where one is being 'fired' for talking too much.
- **HI (8/10):** Galat jawab dein: {player_name} aur {target_name} ke beech breakup simulate karein, jahan ek ko bahut zyada baat karne ke liye 'fire' kiya ja raha ho.
- **Hinglish (10/10):** Wrong answers only: {player_name} aur {target_name} ke beech ek breakup simulate karo, jahan ek ko 'fire' kiya ja raha hai kyunki woh bahut zyada baat karta/karti hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #137 — `gemv2_core_20k_rapid_fire_adult_4c90e88b6f` [Overall 8.33/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `competitive` (['competitive', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Predict which pair will argue next and why. Win a 'chaos token' to force an immediate group hug!
- **HI (8/10):** बताओ कि अगली बार कौन झगड़ा करेगा और क्यों। 'केओस टोकन' जीतो और उन दोनों को तुरंत गले लगवाने पर मजबूर करो!
- **Hinglish (7/10):** Batao ki agli baar kaun jhagda karega aur kyun. 'Chaos token' jeeto aur un dono ko turant gale lagwane par majboor karo!
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `['Forcing a group hug is cringeworthy', 'Encourages meta-gaming that ruins the vibe']`

### #138 — `gemv2_adult_relationship_5k_most_likely_to_adult_ab490ed549` [Overall 8.33/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `funny` (['funny', 'competitive']) | Concept: `relationship_chemistry` | Target: `COUPLE_VS_COUPLE` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to have the most bizarre secret habit that {couple_1_player_1} and {couple_1_player_2} would find absolutely hilarious to mimic?
- **HI (9/10):** Kaun hai jiske paas sabse ajeeb secret aadat hai jise {couple_1_player_1} aur {couple_1_player_2} mimic karke khoob mazaak udayenge?
- **Hinglish (10/10):** Kaun hai jiske paas sabse weird secret habit hai jise {couple_1_player_1} aur {couple_1_player_2} mimic karke khoob fun karenge?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too complex to explain', 'mimicry is a high-effort task that kills flow']`

### #139 — `gemv2_adult_relationship_5k_most_likely_to_adult_f9d677f2ef` [Overall 8.33/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `funny` (['funny', 'savage']) | Concept: `acting_performances` | Target: `INDIVIDUAL` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to perfectly mimic another player's inner monologue while waiting in a long, boring line?
- **HI (9/10):** Kaun hai jo line mein intezaar karte hue kisi aur ki inner monologue ko perfect mimic kar sakta hai?
- **Hinglish (10/10):** Kaun hai jo line mein khade hokar kisi aur ki inner monologue ko perfectly mimic kar sakta hai?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Mimicry is awkward and rarely lands well in a group setting']`

### #140 — `gemv2_adult_relationship_5k_rapid_fire_adult_1d94856f1e` [Overall 8.33/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `competitive` (['competitive', 'savage']) | Concept: `social_observations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Rank everyone here by who would be the first to sell the group out in a zombie apocalypse. You must use specific objects currently in the room as 'evidence' for your brutal ranking.
- **HI (8/10):** Sabko rank karo ki zombie apocalypse mein kaun sabse pehle group ko dhoka dega. Aapko room mein maujood objects ko 'saboot' ki tarah use karke apni brutal ranking justify karni hogi.
- **Hinglish (9/10):** Sabko rank karo ki zombie apocalypse mein kaun sabse pehle group ko dhoka dega. Aapko room mein maujood objects ko 'saboot' ki tarah use karke apni brutal ranking justify karni hogi.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #141 — `gemv2_core_20k_truth_or_dare_normal_956fb5d4e0` [Overall 8.27/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `competitive` (['funny', 'competitive']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Act as a world-leading expert on a totally fake topic while others try to trip you up; if you laugh or stumble, swap roles with the toughest skeptic.
- **HI (8/10):** किसी पूरी तरह से नकली विषय के एक्सपर्ट बनें, जबकि बाकी लोग आपको फंसाने की कोशिश करें। अगर आप हंसे या अटक गए, तो सबसे सख्त सवाल पूछने वाले से रोल बदल लें।
- **Hinglish (9/10):** Kisi bilkul fake topic ke world-leading expert bano jabki baaki log tumhe trap karne ki koshish karein. Agar tum hase ya stumble huye, toh sabse tough skeptic ke saath role swap karlo.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #142 — `gemv2_core_20k_this_or_that_normal_217f2f61b8` [Overall 8.27/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `this_or_that` (`binary`) | `normal` | Mood: `icebreaker` (['icebreaker', 'funny']) | Concept: `group_dilemmas` | Target: `ALL_PLAYERS` | Intensity: `1` | Contact: `none` | Revised: `0`
- **EN (9/10):** Choose which modern societal convenience you would personally banish to the shadow realm forever with a dramatic backstory.
- **HI (7/10):** चुनें कि आज की कौन सी आधुनिक सुविधा को आप हमेशा के लिए खत्म करना चाहेंगे और इसके पीछे की नाटकीय कहानी बताएं।
- **Hinglish (9/10):** Choose karo ki aaj ki kaun si modern convenience ko tum shadow realm mein forever banish karna chahoge dramatic backstory ke sath.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `["Too similar to standard 'what would you ban' icebreakers", 'Lacks specific comedic hook']`

### #143 — `gemv2_core_20k_two_truths_and_a_lie_normal_1b5a7e9139` [Overall 8.27/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `two_truths_and_a_lie` (`theme`) | `normal` | Mood: `mysterious` (['mysterious', 'nostalgic', 'icebreaker']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Share three weird items you still keep from your childhood. Two are genuine relics with a backstory, but one is a completely made-up object from a fake memory. The group has to spot the 'haunted' lie.
- **HI (8/10):** अपने बचपन की तीन ऐसी अजीब चीजें बताएं जो आज भी आपके पास हैं। दो असली यादें हैं और एक पूरी तरह से मनगढ़ंत। ग्रुप को चुनना है कि कौन सा झूठ है।
- **Hinglish (9/10):** Apne bachpan ki teen aisi ajeeb cheezein batao jo aaj bhi tumhare paas hain. Do asli yaadein hain aur ek poori tarah se man-gadhant. Group ko choose karna hai ki kaunsa jhoot hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #144 — `gemv2_core_20k_truth_or_dare_teen_3fb19a7890` [Overall 8.27/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `reckless` (['reckless', 'chaotic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** You are the ruler of an island. Pass one law that would immediately cause a civil war. The person to your left acts as the insurgent leader.
- **HI (8/10):** तुम एक टापू के राजा हो। ऐसा कानून बनाओ जिससे तुरंत गृह युद्ध छिड़ जाए। तुम्हारे बाईं ओर बैठा व्यक्ति विद्रोही नेता बनेगा।
- **Hinglish (9/10):** Tum ek chote island ke ruler ho. Ek aisa law pass karo jo immediately civil war cause kare. Tumhare left wale player ko insurgent leader ban kar revolt karna hoga.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'game_compatibility': 8, 'age_suitability': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'replayability': 8, 'localization_quality': 8, 'instruction_clarity': 8}` | **Adv Flags:** `None`

### #145 — `gemv2_core_20k_never_have_i_ever_teen_acf300ec7d` [Overall 8.27/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `never_have_i_ever` (`statement`) | `teen` | Mood: `mysterious` (['mysterious', 'funny', 'awkward']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Never have I ever played a secret character; try to signal to the entire group that you absolutely hate this party without saying a single word or breaking character.
- **HI (7/10):** मैंने कभी कोई गुप्त किरदार नहीं निभाया; बिना एक शब्द बोले या अपना किरदार तोड़े ग्रुप को ये संकेत देने की कोशिश करो कि तुम्हें ये पार्टी ज़रा भी पसंद नहीं आ रही।
- **Hinglish (9/10):** Never have I ever koi secret character play nahi kiya; bina ek shabd bole ya apna character tode group ko signal karo ki tumhe ye party bilkul pasand nahi aa rahi.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #146 — `gemv2_core_20k_never_have_i_ever_teen_f9424dee96` [Overall 8.27/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `never_have_i_ever` (`statement`) | `teen` | Mood: `funny` (['funny', 'mysterious', 'chaotic']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Never have I ever been a celebrity's secret bodyguard; introduce your friend to the room as an A-list star who is desperately trying to stay undercover.
- **HI (8/10):** मैंने कभी किसी सेलिब्रिटी का बॉडीगार्ड होने का नाटक नहीं किया; अपने दोस्त को ऐसे मिलवाओ जैसे वो कोई बहुत बड़ा स्टार हो जो अपनी पहचान छिपाकर घूम रहा है।
- **Hinglish (9/10):** Never have I ever kisi celebrity ka bodyguard hone ka natak nahi kiya; apne friend ko aise introduce karo jaise wo koi A-list star ho jo apni identity chhupa kar ghum raha hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 7, 'mood_accuracy': 8, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #147 — `gemv2_core_20k_five_second_rule_teen_8f09c3c64c` [Overall 8.27/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `five_second_rule` (`five_second`) | `teen` | Mood: `competitive` (['competitive', 'savage']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Identify the 'bad influence' and the 'enabler' in the pair based purely on their body language.
- **HI (7/10):** इस जोड़ी में कौन 'बुरा असर' डालने वाला है और कौन 'साथ देने वाला', यह उनकी बॉडी लैंग्वेज देखकर बताएं।
- **Hinglish (9/10):** इस जोड़ी में कौन 'बैड इन्फ्लुएंस' है और कौन उसे बढ़ावा देने वाला है, ये सिर्फ उनकी बॉडी लैंग्वेज से बताओ।
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'age_suitability': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `['too personal/potentially mean-spirited', 'kills the party vibe']`

### #148 — `gemv2_core_20k_finish_the_sentence_teen_bd7f7ccc49` [Overall 8.27/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `savage` (['savage', 'chaotic']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Our group's official 'villain origin story' started the night we all collectively decided that we should...
- **HI (9/10):** हमारे ग्रुप की 'विलेन बनने की असली कहानी' उस रात शुरू हुई जब हम सबने तय किया कि हमें...
- **Hinglish (10/10):** Hamare group ki 'villain banne ki asli kahani' us raat shuru hui jab hum sabne tay kiya ki humein...
- **Dimensions <9:** `{'entertainment_value': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #149 — `gemv2_core_20k_finish_the_sentence_teen_793af19afe` [Overall 8.27/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `nostalgic` (['nostalgic', 'awkward']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** The unspoken signal we use when we want to escape an awkward conversation is...
- **HI (9/10):** अजीब बातचीत से बचने के लिए हम जो बिना बोले इशारा इस्तेमाल करते हैं, वह है...
- **Hinglish (10/10):** Ajeeb baatcheet se bachne ke liye hum jo bina bole ishara istemaal karte hain, woh hai...
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #150 — `gemv2_core_20k_never_have_i_ever_adult_94c2b71308` [Overall 8.27/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `savage` (['savage', 'awkward']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever lied about a bad date story to make myself look like the hero of the situation.
- **HI (8/10):** मैंने कभी किसी खराब डेट की कहानी में झूठ बोला हो ताकि मैं खुद को हीरो दिखा सकूँ।
- **Hinglish (9/10):** Never have I ever kisi kharab date ki story mein jhooth bola ho taaki main khud ko hero dikha sakun.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'relationship_relevance': 8, 'unpredictability': 7, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #151 — `gemv2_core_20k_wrong_answers_only_adult_419d2f977e` [Overall 8.27/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (10/10):** Wrong answers only: Describe a delusional 'spiritual awakening' you had at a 3 AM gas station run, and let the group guess if it was divine enlightenment or a massive sugar crash.
- **HI (8/10):** Galat jawab dein: 3 baje raat ko gas station par huye apne delusional 'spiritual awakening' ke baare mein batayein, aur group ko guess karne dein ki woh divine enlightenment tha ya bas sugar crash.
- **Hinglish (10/10):** Wrong answers only: 3 AM gas station run pe huye apne delusional 'spiritual awakening' ke baare mein batao, aur group ko guess karne do ki woh divine enlightenment tha ya bas heavy sugar crash.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too much setup required for a simple guess', 'Feels like a generic internet meme prompt', 'Lacks the punchiness needed for a fast-paced party game']`

### #152 — `gemv2_core_20k_wrong_answers_only_adult_d3f2301ffe` [Overall 8.27/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Host a fake infomercial selling a household object as a tool to mask your personal failures, with a fake celebrity endorsement.
- **HI (8/10):** Galat jawab dein: Ek fake infomercial host karein jismein aap ek common cheez bech rahe hon jo personal failures chupa sake, ek fake celebrity endorsement ke saath.
- **Hinglish (10/10):** Wrong answers only: Ek fake infomercial host karo jahan tum ek common household object ko as a tool bech rahe ho personal failures mask karne ke liye, ek fake celebrity endorsement ke saath.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #153 — `gemv2_adult_relationship_5k_truth_or_dare_adult_0c1abad5e6` [Overall 8.27/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `adult_relationship_5k` (romantic_dares_kissing) | `truth_or_dare` (`dare`) | `adult` | Mood: `spicy` (['spicy', 'romantic']) | Concept: `acting_performances` | Target: `PAIR` | Intensity: `4` | Contact: `light` | Revised: `1`
- **EN (9/10):** Act as undercover agents with {partner_name} trying to hide your burning attraction during a high-stakes mission. End the scene by whispering a secret code word into their ear.
- **HI (8/10):** {partner_name} के साथ अंडरकवर एजेंट्स बनें जो एक जरूरी मिशन के दौरान अपना आकर्षण छुपा रहे हैं। सीन को उनके कान में एक सीक्रेट कोड-वर्ड बोलकर खत्म करें।
- **Hinglish (9/10):** {partner_name} ke saath undercover agents bano jo ek high-stakes mission ke dauran apna burning attraction chupa rahe hain. Scene ko unke kaan mein ek secret code-word whisper karke end karo.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #154 — `gemv2_adult_relationship_5k_most_likely_to_adult_574161b515` [Overall 8.27/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `funny` (['funny', 'competitive']) | Concept: `team_competitions` | Target: `TEAM` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to write the best 'how-to' guide for dating a specific person in the room?
- **HI (8/10):** Kaun hai jo room mein maujood kisi vyakti ko date karne ke liye sabse behtareen 'how-to' guide likhega?
- **Hinglish (10/10):** Kaun hai jo room mein maujood kisi person ko date karne ke liye sabse funny 'how-to' guide likhega?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #155 — `gemv2_adult_relationship_5k_rapid_fire_adult_f1843413d4` [Overall 8.27/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `storytelling` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** Build a story about a failed date where every sentence starts with the next letter of the alphabet. Stutter? Perform the group's dare.
- **HI (8/10):** Ek failed date par story banao jisme har sentence alphabet ke agle letter se shuru ho. Atke? Toh group ka dare pura karo.
- **Hinglish (9/10):** Ek failed date par story banao jisme har sentence alphabet ke agle letter se shuru ho. Atke? Toh group ka dare pura karo.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Alphabet challenges are tedious and kill the momentum of a party']`

### #156 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_d7e0f91e9f` [Overall 8.27/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `spicy` (['spicy', 'funny', 'mysterious']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** The petty secret I’m hiding to keep the peace in this relationship is that I actually...
- **HI (8/10):** इस रिश्ते में शांति बनाए रखने के लिए जो राज मैं छुपा रहा हूँ, वो ये है कि मुझे असल में...
- **Hinglish (10/10):** Is rishte mein shanti banaye rakhne ke liye jo raaz main chupa raha hoon, woh ye hai ki mujhe asal mein...
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too high risk of actual relationship conflict in a party setting', 'Not funny enough to justify the potential awkwardness']`

### #157 — `gemv2_core_20k_truth_or_dare_normal_a3ea3927e7` [Overall 8.2/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** Create a new useless holiday and perform its mandatory celebration dance while holding a glass of water without spilling.
- **HI (8/10):** एक नया बेकार सा त्योहार बनाएं और उसका सेलिब्रेशन डांस करें, साथ ही हाथ में पानी का गिलास पकड़ें बिना उसे गिराए।
- **Hinglish (9/10):** Ek naya useless holiday invent karo aur uska mandatory celebration dance karo, haath mein pani ka glass liye bina spill kiye.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Messy', 'Impractical', "Feels like a forced 'random' challenge"]`

### #158 — `gemv2_core_20k_would_you_rather_normal_a3c96d587f` [Overall 8.2/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `would_you_rather` (`dilemma`) | `normal` | Mood: `mysterious` (['mysterious', 'deep']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Would you rather know exactly when the first person in this room will reveal a dark secret or be the one to keep a secret for the rest of your life?
- **HI (7/10):** क्या आप यह जानना चाहेंगे कि कमरे में कौन सबसे पहले अपना राज खोलेगा या जीवन भर कोई रहस्य अपने पास छिपाकर रखना चाहेंगे?
- **Hinglish (9/10):** Kya aap exact jaanna chahenge ki room mein kaun sabse pehle apna koi dark secret reveal karega, ya phir lifetime tak kisi secret ko chupakar rakhne wala insaan banna चाहेंगे?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `['creates unnecessary tension', 'not a fun game mechanic']`

### #159 — `gemv2_core_20k_this_or_that_normal_ef4334d823` [Overall 8.2/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `this_or_that` (`binary`) | `normal` | Mood: `icebreaker` (['icebreaker', 'funny']) | Concept: `creative_confessions` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Confess the most baffling, utterly pointless lie you maintained for over a month as an adult just to see if anyone would notice.
- **HI (8/10):** एक ऐसी बेतुकी और फालतू झूठ का खुलासा करें जिसे आपने बड़े होने के बावजूद एक महीने से ज्यादा समय तक चलाए रखा हो।
- **Hinglish (9/10):** Ek aisi baffing aur faltu jhooth ka khulasa karo jise tumne adult hone ke baad bhi ek mahine se zyada sustain kiya ho, bas ye dekhne ke liye ki koi notice karta hai ya nahi.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too vulnerable for a casual party setting.', 'Sounds like a generic icebreaker question from a corporate HR seminar.']`

### #160 — `gemv2_core_20k_hot_seat_teen_062ccbe340` [Overall 8.2/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `hot_seat` (`hot_seat`) | `teen` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Pitch the most absurd, useless business idea to the group, but defend it with the confidence of a billionaire shark.
- **HI (8/10):** समूह को सबसे बेकार बिज़नेस आईडिया बेचें, लेकिन उसे एक अरबपति की तरह पूरे कॉन्फिडेंस के साथ डिफेंड करें।
- **Hinglish (10/10):** Group ko sabse faltu aur useless business idea becho, par use ek billionaire ki tarah poore confidence ke saath defend karo.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 6, 'mood_accuracy': 8, 'relationship_relevance': 8, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #161 — `gemv2_core_20k_finish_the_sentence_teen_5e8bbfea85` [Overall 8.2/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** If {player_name} were a contestant on a trashy reality show, their exit interview would definitely blame their failure on...
- **HI (9/10):** अगर {player_name} किसी घटिया रियलिटी शो के कंटेस्टेंट होते, तो हारने के बाद वो इंटरव्यू में सारा इल्जाम किस पर डालते...
- **Hinglish (10/10):** Agar {player_name} kisi ghatiya reality show ke contestant hote, toh harne ke baad wo interview mein saara ilzaam kis par daalte...
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'age_suitability': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #162 — `gemv2_core_20k_finish_the_sentence_teen_474b11e133` [Overall 8.2/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `nostalgic` (['nostalgic', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** If we were forced to start a secret club based on our weirdest childhood obsessions, the mandatory initiation ritual would be...
- **HI (8/10):** अगर हमें बचपन के अपने अजीबोगरीब शौक पर आधारित एक सीक्रेट क्लब बनाना पड़े, तो जॉइन करने की पहली रस्म होगी...
- **Hinglish (9/10):** Agar humein bachpan ke apne ajeebogareeb shauk par aadharit ek secret club banana pade, toh join karne ki pehli rasm hogi...
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 7, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #163 — `gemv2_core_20k_never_have_i_ever_adult_135d7cab10` [Overall 8.2/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `spicy` (['spicy', 'awkward']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Never have I ever pretended to hate a popular dating 'ick' just to fit in, while secretly finding it kind of hot.
- **HI (7/10):** मैंने कभी किसी डेटिंग 'ick' को सिर्फ दूसरों के सामने बुरा नहीं कहा, जबकि मुझे अंदर से वह पसंद था।
- **Hinglish (10/10):** Never have I ever kisi popular dating 'ick' ko fake hate kiya, jabki andar se woh mujhe actually hot lagta tha.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #164 — `gemv2_adult_relationship_5k_truth_or_dare_adult_6fb5bb85de` [Overall 8.2/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (romantic_dares_kissing) | `truth_or_dare` (`dare`) | `adult` | Mood: `reckless` (['reckless', 'spicy']) | Concept: `unexpected_hypotheticals` | Target: `INDIVIDUAL` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** If this room were a luxury hotel, which player would be your 'forbidden' roommate for a night, and what's the one thing you'd do to test their boundaries? The choice can veto you.
- **HI (8/10):** अगर यह कमरा एक लग्जरी होटल होता, तो कौन सा खिलाड़ी आपकी 'वर्जित' रूममेट होती और आप उनकी हदें परखने के लिए क्या करते? वो खिलाड़ी मना भी कर सकता है।
- **Hinglish (9/10):** agar ye room ek luxury hotel hota, toh kaunsa player tumhara 'forbidden' roommate hota aur tum unki limits test karne ke liye kya karte? Woh player tumhe veto bhi kar sakta hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `["The phrasing 'forbidden roommate' and 'test their boundaries' sounds like a generic AI-generated prompt that feels creepy rather than fun in a real-world social setting.", "The 'veto' mechanic is clunky and kills the momentum of a party game."]`

### #165 — `gemv2_adult_relationship_5k_most_likely_to_adult_2958034e98` [Overall 8.2/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `savage` (['savage', 'deep']) | Concept: `group_dilemmas` | Target: `SUBGROUP` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who is most likely to be branded 'guilty' by the {selected_subgroup} for choosing to protect a partner's dirty little secret instead of spilling the tea?
- **HI (8/10):** कौन {selected_subgroup} की नज़र में 'गिल्टी' साबित होगा क्योंकि उन्होंने सच बताने के बजाय अपने पार्टनर का गंदा राज छुपाया?
- **Hinglish (9/10):** Kaun {selected_subgroup} ki nazar mein 'guilty' sabit hoga kyunki unhone sach batane ke bajaye apne partner ka ganda raaz chupaya?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 7, 'mood_accuracy': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #166 — `gemv2_adult_relationship_5k_most_likely_to_adult_9b812f237e` [Overall 8.2/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `romantic` (['romantic', 'nostalgic']) | Concept: `storytelling` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to tell the best 'worst-best night' story with {partner_name} while tricking the group with one lie?
- **HI (9/10):** Kaun hai jo {partner_name} ke saath apni 'worst-best night' ki kahani sunakar sabko ek jhoot se ullu banayega?
- **Hinglish (10/10):** Kaun hai jo {partner_name} ke saath apni 'worst-best night' ki story sunakar sabko ek jhoot se ullu banayega?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 8, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too many rules for one prompt', 'confusing structure']`

### #167 — `gemv2_adult_relationship_5k_most_likely_to_adult_43b71bd050` [Overall 8.2/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `creative_confessions` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to be voted a 'mastermind' for keeping a secret folder of screenshot arguments?
- **HI (9/10):** Kaun hai jise screenshot arguments ka folder rakhne ke liye 'mastermind' vote kiya jayega?
- **Hinglish (10/10):** Kaun hai jise screenshot arguments ka folder rakhne ke liye 'mastermind' vote kiya jayega?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #168 — `gemv2_adult_relationship_5k_rapid_fire_adult_cae9de629a` [Overall 8.2/10 | Min 8.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `competitive` (['competitive', 'funny']) | Concept: `predictions` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** {player_name} and {target_name}, predict each other's reactions to bizarre news headlines. If you guess right, you get to force them to perform that reaction.
- **HI (8/10):** {player_name} aur {target_name}, ajeeb news headlines par ek dusre ke reaction predict karo. Agar sahi guess kiya, toh aap unhe woh reaction karne par majboor kar sakte ho.
- **Hinglish (9/10):** {player_name} aur {target_name}, ajeeb news headlines par ek dusre ke reaction predict karo. Agar sahi guess kiya, toh aap unhe woh reaction karne par majboor kar sakte ho.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #169 — `gemv2_core_20k_truth_or_dare_normal_c1915ccf1a` [Overall 8.13/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Pitch a chaotic, low-budget reality show reboot of a classic fairytale, forcing the group to add three bizarre plot twists to your pitch.
- **HI (8/10):** किसी पुरानी कहानी का एक अजीब और सस्ते रियलिटी शो जैसा नया वर्जन पिच करें, और ग्रुप को इसमें तीन अजीब ट्विस्ट जोड़ने के लिए मजबूर करें।
- **Hinglish (9/10):** Kisi classic fairytale ka ek chaotic aur low-budget reality show reboot pitch karo, aur group ko majboor karo ki wo tumhari pitch mein teen bizarre twists daalein.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #170 — `gemv2_core_20k_truth_or_dare_normal_4a2a84ebe2` [Overall 8.13/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** Perform a live demonstration of a made-up secret talent using only your mouth to create all the sound effects.
- **HI (8/10):** अपने बनाए हुए किसी अजीब 'सीक्रेट टैलेंट' का लाइव प्रदर्शन करें और उसमें इस्तेमाल होने वाले सारे साउंड इफेक्ट्स सिर्फ अपने मुंह से निकालें।
- **Hinglish (9/10):** Ek fake secret talent ka live demonstration do aur performance ke saare sound effects sirf apne muh se nikalo.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Cringe-inducing', 'High potential for awkward silence']`

### #171 — `gemv2_core_20k_would_you_rather_normal_cf9eeafa9f` [Overall 8.13/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `would_you_rather` (`dilemma`) | `normal` | Mood: `mysterious` (['mysterious', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Would you rather win a fake award for 'Most Likely to Start a Secret Society' or be officially banned from your local grocery store for a mysterious reason?
- **HI (7/10):** क्या आप 'सबसे ज्यादा सीक्रेट सोसाइटी बनाने वाले' का अवार्ड जीतना चाहेंगे या रहस्यमयी कारण से अपनी दुकान से बैन होना चाहेंगे?
- **Hinglish (10/10):** Kya aap 'Most Likely to Start a Secret Society' ka fake award jeetna chahenge ya kisi mysterious wajah se apni local grocery store se ban hona chahenge?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'game_compatibility': 8, 'relationship_relevance': 7, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `['cliché', 'lacks punchline']`

### #172 — `gemv2_core_20k_this_or_that_normal_89d979a8e8` [Overall 8.13/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `this_or_that` (`binary`) | `normal` | Mood: `icebreaker` (['icebreaker', 'mysterious']) | Concept: `quick_thinking` | Target: `INDIVIDUAL` | Intensity: `1` | Contact: `none` | Revised: `0`
- **EN (9/10):** Name three items you would grab from a burning luxury hotel room if your life depended on looking deeply mysterious.
- **HI (7/10):** आग लगे हुए लग्जरी होटल के कमरे से ऐसी तीन चीजें उठाइए जिन्हें देखकर आप सबसे ज्यादा रहस्यमयी लगें।
- **Hinglish (9/10):** Jalte hue luxury hotel room se teen aisi cheezein uthao jinhe dekh kar tum sabse zyada mysterious lago.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `["Cliché 'what would you grab' prompt", 'Lacks genuine humor potential']`

### #173 — `gemv2_core_20k_friendship_test_normal_92a092f637` [Overall 8.13/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `friendship_test` (`preference`) | `normal` | Mood: `awkward` (['awkward', 'funny']) | Concept: `friendship_test` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** What is the most 'glitch in the matrix' personality quirk that makes {player_name} hilariously chaotic?
- **HI (8/10):** {player_name} की वो कौन सी अजीब हरकत है जिसे देखकर लगता है कि उनका 'सिस्टम हैंग' हो गया है?
- **Hinglish (9/10):** {player_name} ki woh konsi ajeeb harkat hai jise dekhkar lagta hai ki unka 'system hang' ho gaya hai?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 8, 'originality': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `["The phrasing 'glitch in the matrix' is overused internet slang that feels forced in person.", 'Too abstract for a quick party laugh.']`

### #174 — `gemv2_core_20k_truth_or_dare_teen_1e65f19106` [Overall 8.13/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `savage` (['savage', 'awkward']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** Simulate the worst way to introduce two people who you know will hate each other. Both participants must keep that 'vibe' for two rounds.
- **HI (8/10):** दो लोगों को मिलाने का सबसे बुरा तरीका अपनाओ जिनके बारे में तुम्हें पता है कि वो एक-दूसरे को नापसंद करेंगे। दोनों को अगले दो राउंड तक वो 'वाइब' बनाए रखनी होगी।
- **Hinglish (9/10):** Do aise logo ko introduce karne ka worst tareeka simulate karo jo ek dusre ko hate karenge. Participants ko next two rounds tak wahi 'vibe' maintain karni hogi.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'game_compatibility': 8, 'age_suitability': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8}` | **Adv Flags:** `None`

### #175 — `gemv2_core_20k_wrong_answers_only_teen_cec682ea0a` [Overall 8.13/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Pick a random baby photo of someone here and invent a scandalous, unhinged secret about their early childhood years.
- **HI (8/10):** Sirf galat jawab den: Kisi ki bachpan ki photo chuno aur unke bachpan ke baare mein koi ekdum ghatiya aur ajeeb raaz banao.
- **Hinglish (9/10):** Sirf galat jawab den: Kisi ki bachpan ki photo uthao aur uske bachpan ka koi ekdum scandalous aur unhinged raaz banao.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 7, 'mood_accuracy': 8, 'age_suitability': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Potentially offensive or invasive', 'Lacks a clear game mechanic']`

### #176 — `gemv2_core_20k_never_have_i_ever_adult_2b25aedcd7` [Overall 8.13/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever used a cringey pet name in public that made everyone else uncomfortable.
- **HI (7/10):** मैंने कभी सबके सामने कोई इतना अजीब पेट नाम इस्तेमाल किया हो कि सब असहज हो गए हों।
- **Hinglish (9/10):** Never have I ever sabke samne koi itna cringe sa pet name use kiya ho ki sab awkward ho gaye hon.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'game_compatibility': 8, 'relationship_relevance': 8, 'unpredictability': 7, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #177 — `gemv2_core_20k_rapid_fire_adult_0b38b51f96` [Overall 8.13/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `chaotic` (['chaotic', 'mysterious']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** One of you is a Saboteur trying to fit the word 'taxidermy' into our story. Can the group catch them?
- **HI (8/10):** तुम में से एक 'तोड़फोड़ करने वाला' है जो कहानी में 'टैक्सीडर्मी' शब्द फिट करने की कोशिश कर रहा है। क्या ग्रुप उसे पकड़ पाएगा?
- **Hinglish (7/10):** Tum mein se ek 'todfod karne wala' hai jo kahani mein 'taxidermy' shabd fit karne ki koshish kar raha hai. Kya group use pakad payega?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 7, 'cultural_relevance': 7, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `["The word 'taxidermy' is too specific and random to be funny", 'Mechanic is a tired trope in social deduction games']`

### #178 — `gemv2_adult_relationship_5k_most_likely_to_adult_50f71b619a` [Overall 8.13/10 | Min 8.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `mysterious` (['savage', 'mysterious']) | Concept: `bluffing` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who is most likely to weaponize an 'unpopular opinion' just to hide their secret, slightly embarrassing, and very passionate guilty pleasure?
- **HI (8/10):** कौन अपनी एक 'अनपॉपुलर ओपिनियन' का इस्तेमाल अपने उस सीक्रेट, थोड़े शर्मनाक और पैशनेट शौक को छुपाने के लिए करेगा?
- **Hinglish (9/10):** Kaun apni ek 'unpopular opinion' ka istemaal apne us secret, thode sharmnaak aur passionate guilty pleasure ko chupaane ke liye karega?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 8, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['The phrasing is overly complex and convoluted.', "It tries to force a 'mysterious' vibe that doesn't translate well to a fast-paced party game."]`

### #179 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_3bbcbd4d19` [Overall 8.13/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `awkward` (['awkward', 'savage']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** The biggest red flag I've ever ignored on a date was that they insisted on...
- **HI (9/10):** डेट पर मैंने जिस सबसे बड़े रेड फ्लैग को नज़रअंदाज़ किया, वो ये था कि उन्होंने ज़िद की कि...
- **Hinglish (10/10):** Date par maine jis sabse bade red flag ko nazar-andaz kiya, woh ye tha ki unhone zid ki ki...
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #180 — `gemv2_core_20k_truth_or_dare_normal_c1d3751c63` [Overall 8.07/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `reckless` (['reckless', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Invent the most elaborate, fake criminal record you possess involving a mundane household object, and let the group vote on your prison sentence.
- **HI (8/10):** घरेलू सामान का इस्तेमाल करके अपनी सबसे बड़ी नकली आपराधिक कहानी सुनाएं और ग्रुप तय करेगा कि आपको कितनी सजा मिलनी चाहिए।
- **Hinglish (9/10):** Ek mundane household object se related apni sabse elaborate fake criminal record story batao aur group decide karega ki tumhe kitni lambi jail hogi.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 7, 'mood_accuracy': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too much setup time for a low-payoff joke', 'Feels like a forced improv exercise']`

### #181 — `gemv2_core_20k_truth_or_dare_normal_67338c924d` [Overall 8.07/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Pick an item on the table and invent a ridiculous 'Doomsday' scenario where that specific object is the only thing capable of saving humanity.
- **HI (8/10):** टेबल पर रखी किसी चीज को चुनें और एक बेतुका 'दुनिया खत्म होने वाली है' वाला सीन बनाएं जहाँ वही चीज पूरी इंसानियत को बचा सकती है।
- **Hinglish (9/10):** Table pe padi koi bhi cheez uthao aur ek ridiculous 'Doomsday' scenario banao jahan wo specific object hi puri humanity ko bacha sakta hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['cliché', 'boring', 'sounds_ai_generated']`

### #182 — `gemv2_core_20k_truth_or_dare_normal_af6070405a` [Overall 8.07/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `reckless` (['reckless', 'chaotic']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `5` | Contact: `none` | Revised: `0`
- **EN (9/10):** Re-enact a mundane task like ordering coffee as secret agents conveying a high-stakes bomb threat, without blinking for the entire duration.
- **HI (8/10):** कॉफी ऑर्डर करने जैसे साधारण काम को ऐसे करें जैसे आप सीक्रेट एजेंट हों और बम की धमकी दे रहे हों, बिना पलक झपकाए।
- **Hinglish (9/10):** Coffee order karne jaisa simple task aise act karo jaise tum secret agents ho bomb threat de rahe ho, bina blink kiye.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'age_suitability': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `["The 'not blinking' constraint is annoying rather than funny", 'Too much focus on a physical gimmick']`

### #183 — `gemv2_core_20k_most_likely_to_normal_0f13932626` [Overall 8.07/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `most_likely_to` (`nomination`) | `normal` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who is most likely to walk with such aggressive confidence that nobody realizes they are completely lost in the wrong city?
- **HI (9/10):** कौन इतने कॉन्फिडेंस के साथ गलत रास्ते पर चलेगा कि किसी को पता ही नहीं चलेगा कि वो पूरी तरह रास्ता भटक चुका है?
- **Hinglish (9/10):** Kaun itne confidence ke saath galat raaste par chalega ki kisi ko pata hi nahi chalega ki wo poori tarah raasta bhatak chuka hai?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #184 — `gemv2_core_20k_truth_or_dare_teen_7b20137c8b` [Overall 8.07/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `savage` (['savage', 'competitive']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Create a conspiracy theory about the other team using only items on the table. The target team must dismantle it by finding a logical fallacy.
- **HI (8/10):** टेबल पर रखी चीजों का इस्तेमाल करके दूसरी टीम के खिलाफ एक साजिश रचो। टारगेट टीम को इसे एक लॉजिकल कमी ढूंढकर तोड़ना होगा।
- **Hinglish (9/10):** Table par rakhi cheezon se dusri team ke against ek 'conspiracy theory' create karo. Target team ko logic fallacy point out karke theory dismantle karni hogi.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #185 — `gemv2_core_20k_truth_or_dare_teen_7ab928d04e` [Overall 8.07/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `savage` (['savage', 'competitive']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Couples must debate which one of them is the 'villain' of their relationship in a fake heist movie. Other couples act as the jury.
- **HI (8/10):** कपल्स को बहस करनी है कि हीस्ट मूवी में उनके रिश्ते का 'विलेन' कौन है। बाकी कपल्स जूरी बनेंगे।
- **Hinglish (9/10):** Couples ko debate karna hai ki kaun unke relationship ka 'villain' hai ek hypothetical heist movie mein. Baki couples jury ban kar verdict decide karenge.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'age_suitability': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #186 — `gemv2_core_20k_five_second_rule_teen_30d09543f4` [Overall 8.07/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `five_second_rule` (`five_second`) | `teen` | Mood: `chaotic` (['funny', 'chaotic', 'savage']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Name three professions that would become absolutely unhinged if every employee was completely wasted.
- **HI (6/10):** ऐसे तीन पेशों के नाम बताएं जो पूरी तरह से अफरातफरी और पागलपन वाले हो जाएंगे अगर वहां का हर कर्मचारी नशे में धुत हो।
- **Hinglish (9/10):** ऐसे तीन काम बताओ जो पूरी तरह से अनहिंग्ड और खतरनाक हो जाएंगे अगर उनमें काम करने वाला हर बंदा नशे में धुत हो।
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'age_suitability': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 6, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #187 — `gemv2_core_20k_finish_the_sentence_teen_9451552cf0` [Overall 8.07/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `nostalgic` (['nostalgic', 'funny']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** That one time we all thought we were going to be famous, it was because we tried to...
- **HI (9/10):** वो एक बार जब हमें लगा कि हम मशहूर होने वाले हैं, वो इसलिए क्योंकि हमने...
- **Hinglish (10/10):** Woh ek baar jab humein laga ki hum mashoor hone waale hain, woh isliye kyunki humne...
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #188 — `gemv2_core_20k_finish_the_sentence_teen_b8c8de54d3` [Overall 8.07/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `nostalgic` (['nostalgic', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** In ten years, the headline about this group in the local paper will read...
- **HI (9/10):** दस साल बाद, लोकल अखबार में हमारे इस ग्रुप के बारे में हेडलाइन होगी...
- **Hinglish (10/10):** Das saal baad, local akhbar mein hamare is group ke baare mein headline hogi...
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #189 — `gemv2_adult_relationship_5k_rapid_fire_adult_283d7d022d` [Overall 8.07/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `romantic` (['romantic', 'chaotic']) | Concept: `improvisation` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** {player_name} and {target_name}, act out a breakup in a shark tank. When the audience makes a sound, you must instantly change your emotional intensity.
- **HI (8/10):** {player_name} aur {target_name}, ek shark tank mein breakup ka scene act karo. Jab audience koi sound kare, toh aapko turant apni emotional intensity badalni hogi.
- **Hinglish (9/10):** {player_name} aur {target_name}, ek shark tank mein breakup ka scene act karo. Jab audience koi sound kare, toh aapko turant apni emotional intensity badalni hogi.
- **Dimensions <9:** `{'entertainment_value': 8, 'mood_accuracy': 8, 'game_compatibility': 7, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8}` | **Adv Flags:** `['The premise is nonsensical and lacks a clear comedic hook', 'Too abstract for a party game']`

### #190 — `gemv2_adult_relationship_5k_rapid_fire_adult_b253258e08` [Overall 8.07/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `chaotic` (['chaotic', 'competitive']) | Concept: `unexpected_hypotheticals` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Pick a controversial moral dilemma and argue it with intensity. Then, instantly swap sides to defend the position you actually hate most with the most ridiculous logic possible.
- **HI (8/10):** Ek controversial moral dilemma chuno aur poori intensity se argue karo. Phir, turant side swich karo aur us position ko defend karo jo aapko sabse zyada na-pasand hai, woh bhi sabse faltu logic ke saath.
- **Hinglish (9/10):** Ek controversial moral dilemma chuno aur poori intensity se argue karo. Phir, turant side swich karo aur us position ko defend karo jo aapko sabse zyada na-pasand hai, woh bhi sabse faltu logic ke saath.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 7, 'cultural_relevance': 8, 'unpredictability': 8, 'replayability': 7, 'localization_quality': 8}` | **Adv Flags:** `["Debating moral dilemmas is a 'debate club' activity, not a party activity.", 'It feels like a homework assignment rather than a game.', "The 'swap sides' mechanic is a tired trope in party games."]`

### #191 — `gemv2_adult_relationship_5k_would_you_rather_adult_5dd7e8b655` [Overall 8.07/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (bold_relationship_questions) | `would_you_rather` (`dilemma`) | `adult` | Mood: `mysterious` (['mysterious', 'deep']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Would you rather know exactly what your partner is thinking at all times or never know what they are thinking ever again?
- **HI (8/10):** क्या आप जानना चाहेंगे कि आपका पार्टनर हर समय क्या सोच रहा है या फिर कभी न जान पाएं कि वे क्या सोच रहे हैं?
- **Hinglish (9/10):** Would you rather hamesha janna chahenge ki aapka partner kya soch raha hai ya kabhi na jaan payein ki woh kya soch rahe hain?
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'game_compatibility': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['cliché', 'too heavy for a party']`

### #192 — `gemv2_core_20k_most_likely_to_normal_80366909b6` [Overall 8.0/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `most_likely_to` (`nomination`) | `normal` | Mood: `competitive` (['competitive', 'funny']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who is most likely to start an intense, heated debate on whether wearing socks with sandals is a fashion crime or a genius move?
- **HI (9/10):** कौन इस बात पर जबरदस्त बहस छिड़ देगा कि सैंडल के साथ मोजे पहनना एक फैशन क्राइम है या फिर एकदम जीनियस मूव?
- **Hinglish (9/10):** Kaun is baat par zabardast behas chhid dega ki sandals ke saath socks pehenna ek fashion crime hai ya phir ek genius move?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'cultural_relevance': 8, 'unpredictability': 6, 'replayability': 6, 'intensity_accuracy': 8}` | **Adv Flags:** `['cliché', 'outdated', 'boring']`

### #193 — `gemv2_core_20k_this_or_that_normal_aa6a8f8526` [Overall 8.0/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `this_or_that` (`binary`) | `normal` | Mood: `funny` (['funny', 'reckless']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Invent an elaborate, panic-induced excuse involving local raccoons and a massive appliance failure to escape the party right now.
- **HI (8/10):** पार्टी से अभी निकलने के लिए एक शानदार, घबराहट भरा बहाना बनाएं जिसमें रैकुन का आतंक और कोई घरेलू उपकरण का फटना शामिल हो।
- **Hinglish (9/10):** Party se abhi nikalne ke liye ek shandar, panic-induced bahana banao jisme local raccoons ka aatank aur koi appliance ka phatna shamil ho.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 6, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['The premise of leaving the party is counter-productive to a social game.', 'The raccoon/appliance trope is tired and lacks genuine comedic potential.']`

### #194 — `gemv2_core_20k_wrong_answers_only_teen_2be88f3247` [Overall 8.0/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `savage` (['savage', 'funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Wrong answers only: Describe {target_name} as a glitchy, sentient smart-fridge that has gained consciousness, and explain the exact code to reboot them when they get hangry.
- **HI (8/10):** Sirf galat jawab den: {target_name} ko ek aise smart-fridge ki tarah describe karo jisme jaan aa gayi ho, aur batao ki jab unhe bhookh lage toh unhe reboot karne ka secret code kya hai.
- **Hinglish (9/10):** Sirf galat jawab den: {target_name} ko ek aise glitchy smart-fridge ki tarah describe karo jisme consciousness aa gayi hai, aur batao ki unke hangry hone par unhe reboot karne ka kya code hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #195 — `gemv2_core_20k_wrong_answers_only_teen_2b599accd0` [Overall 8.0/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Narrate a stranger's life from across a cafe, incorporating random room props like a shoe into the backstory.
- **HI (9/10):** Sirf galat jawab den: Cafe mein baithe kisi ajnabi ki life narrate karo, aur room ki cheezein jaise joota uski backstory mein include karo.
- **Hinglish (10/10):** Sirf galat jawab den: Cafe mein baithe kisi stranger ki life narrate karo, aur room ke props jaise ki ek shoe ko unki backstory mein include karo.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 8, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #196 — `gemv2_core_20k_never_have_i_ever_adult_44e469d060` [Overall 8.0/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Never have I ever tried to act like a smooth movie character on a date and ended up looking like a complete clown.
- **HI (7/10):** मैंने कभी डेट पर किसी फिल्म स्टार की तरह स्वैग दिखाने की कोशिश की है और आखिर में खुद का मज़ाक बनवा बैठा।
- **Hinglish (10/10):** Never have I ever date par kisi smooth movie character ki tarah act karne ki koshish ki hai aur end mein complete clown lag raha tha.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #197 — `gemv2_core_20k_never_have_i_ever_adult_22a546ca87` [Overall 8.0/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `spicy` (['spicy', 'savage']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever thought something was a huge turn-off even if the person was very attractive.
- **HI (7/10):** मुझे कभी कोई चीज़ बहुत बेकार लगी हो, भले ही सामने वाला इंसान कितना भी आकर्षक क्यों न हो।
- **Hinglish (9/10):** Mujhe kabhi koi cheez bahut turn-off lagi ho, bhale hi samne wala banda kitna bhi attractive kyun na ho.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 8, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too vague', 'Lacks specific scenario']`

### #198 — `gemv2_core_20k_rapid_fire_adult_c8a8eb9624` [Overall 8.0/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `reckless` (['reckless', 'savage']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Draft a brutal backhanded compliment for the person to your left. Recipient, read it aloud with the unbothered grace of a wedding toast.
- **HI (8/10):** अपने बाईं ओर बैठे व्यक्ति के लिए एक जहरीला कॉम्प्लीमेंट लिखो। जिसे ये मिला है, वो इसे शादी के टोस्ट की तरह पूरी शांति और अदा के साथ पढ़कर सुनाएगा।
- **Hinglish (9/10):** Apne baayi or baithe vyakti ke liye ek zehreela compliment likho. Jise ye mila hai, wo ise shaadi ke toast ki tarah poori shaanti aur ada ke saath padhkar sunayega.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['high risk of genuine social friction', 'backhanded compliments often kill the mood rather than creating fun']`

### #199 — `gemv2_core_20k_hot_seat_adult_e816fcf691` [Overall 8.0/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `deep` (['deep', 'nostalgic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Share the childhood ambition you abandoned because a random adult laughed at you once.
- **HI (8/10):** बचपन का वो सपना बताएं जिसे आपने इसलिए छोड़ दिया क्योंकि किसी बड़े ने आप पर हंस दिया था।
- **Hinglish (9/10):** Bachpan ka wo sapna batao jise aapne isliye chhod diya kyunki kisi bade ne aap par hans diya tha.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too sad/cliché', 'Not a party vibe']`

### #200 — `gemv2_adult_relationship_5k_most_likely_to_adult_006e25931e` [Overall 8.0/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `romantic` (['romantic', 'nostalgic']) | Concept: `relationship_chemistry` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to name the perfect song that represents their current vibe with {partner_name}?
- **HI (9/10):** Kaun hai jo {partner_name} ke saath apni current vibe ko represent karne wala perfect gaana choose karega?
- **Hinglish (10/10):** Kaun hai jo {partner_name} ke saath apni current vibe ko represent karne wala perfect song choose karega?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #201 — `gemv2_adult_relationship_5k_would_you_rather_adult_e88c904d5d` [Overall 8.0/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (bold_relationship_questions) | `would_you_rather` (`dilemma`) | `adult` | Mood: `mysterious` (['mysterious', 'funny']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Would you rather discover your partner has been lying about a silly, harmless habit for years or find out they’ve been secretly planning a massive, over-the-top surprise that changes everything?
- **HI (8/10):** क्या आप यह जानना चाहेंगे कि आपका पार्टनर सालों से किसी छोटी सी आदत के बारे में झूठ बोल रहा है, या यह पता चले कि उन्होंने कोई बड़ा सरप्राइज प्लान किया है जो सब कुछ बदल देगा?
- **Hinglish (9/10):** Would you rather yeh jaanna chahenge ki aapka partner saalon se kisi choti si aadat ke baare mein jhooth bol raha hai, ya yeh pata chale ki unhone koi bada surprise plan kiya hai jo sab kuch badal dega?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['The options are too lopsided and lack real tension', 'The phrasing is overly wordy and lacks punch']`

### #202 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_8dfd319163` [Overall 8.0/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** If I had to charm my way out of an awkward silence, I would start by loudly praising...
- **HI (8/10):** अगर मुझे किसी अजीब खामोशी से बाहर निकलना हो, तो मैं चिल्लाकर तारीफ करना शुरू करूँगा...
- **Hinglish (9/10):** Agar mujhe kisi ajeeb khamoshi se bahar nikalna ho, toh main chillakar taareef karna shuru karunga...
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'game_compatibility': 8, 'relationship_relevance': 7, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #203 — `gemv2_core_20k_truth_or_dare_normal_f5533f47dc` [Overall 7.93/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `savage` (['funny', 'savage']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Give a 30-second over-the-top, dramatic 'funeral speech' for an outfit {friend_name} is wearing that you think is a fashion crime.
- **HI (8/10):** {friend_name} ने जो कपड़े पहने हैं, अगर वो फैशन के हिसाब से गलत हैं, तो उनके लिए 30 सेकंड का एक बहुत ही ड्रामेटिक 'शोक संदेश' सुनाएं।
- **Hinglish (9/10):** {friend_name} ne jo kapde pehne hain, agar wo fashion disaster hain, toh unke liye 30 second ka ek over-the-top, dramatic 'funeral speech' do.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'game_compatibility': 8, 'age_suitability': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #204 — `gemv2_core_20k_friendship_test_normal_aab5436b44` [Overall 7.93/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `friendship_test` (`preference`) | `normal` | Mood: `awkward` (['awkward', 'funny']) | Concept: `friendship_test` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** What specific, weird habit makes {player_name} the absolute worst roommate to live with?
- **HI (9/10):** {player_name} की वो कौन सी अजीब आदत है जिसे देख कर मन करता है कि उन्हें घर से बाहर निकाल दें?
- **Hinglish (9/10):** {player_name} ki woh konsi ajeeb habit hai jise dekh kar mann karta hai ki unhe ghar se bahar nikal dein?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `['Can easily turn into genuine, unfunny criticism that ruins the party mood.', 'Too cliché for a friendship test.']`

### #205 — `gemv2_core_20k_truth_or_dare_teen_32c0e10fb4` [Overall 7.93/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `mysterious` (['mysterious', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Perform a silent, Oscar-worthy reaction to a secret text message that only you can see. The room must guess the context: was it a brutal breakup, a firing, or a massive win?
- **HI (8/10):** एक सीक्रेट मैसेज देखकर चुपचाप ऑस्कर-लेवल का रिएक्शन दो जो सिर्फ तुम्हें दिख रहा है। बाकी लोग गेस करेंगे कि वो क्या था: ब्रेकअप, नौकरी से निकाला जाना, या कोई बड़ी जीत?
- **Hinglish (10/10):** Ek secret text message ke liye silent, Oscar-worthy reaction do jo sirf tum dekh sakte ho. Room ko guess karna hai context: kya wo brutal breakup tha, firing thi, ya koi massive win?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 8, 'originality': 8, 'mood_accuracy': 7, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #206 — `gemv2_core_20k_hot_seat_teen_2a776d10e8` [Overall 7.93/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `hot_seat` (`hot_seat`) | `teen` | Mood: `mysterious` (['mysterious', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Predict a bizarre, oddly specific fate that is guaranteed to happen to everyone in this room within the next six months.
- **HI (7/10):** अगले छह महीनों में इस कमरे में मौजूद सभी लोगों के साथ होने वाली एक अजीब और सटीक भविष्यवाणियां करें।
- **Hinglish (8/10):** Next six months mein is room mein maujood sabhi logon ke saath hone wali ek ajeeb aur specific bhavishyavani (prediction) karo.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #207 — `gemv2_core_20k_wrong_answers_only_teen_4a0e9ed222` [Overall 7.93/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `savage` (['savage', 'chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Wrong answers only: Defend a cursed opinion like 'socks with sandals are peak high-fashion' in 10 seconds using the most pretentious, aristocratic British accent you can muster.
- **HI (8/10):** Sirf galat jawab den: Ek ajeeb opinion ko defend karo jaise 'socks with sandals' peak fashion hai, 10 second mein, ek pretentious aristocratic British accent mein.
- **Hinglish (9/10):** Sirf galat jawab den: Ek cursed opinion ko defend karo jaise 'socks with sandals peak high-fashion hai' 10 second mein, ek super pretentious aristocratic British accent use karke.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #208 — `gemv2_core_20k_truth_or_dare_adult_874e1d6995` [Overall 7.93/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `deep` (['deep', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** The group must reach a consensus: is it better to expose a truth about a mutual acquaintance or preserve a necessary lie to keep peace?
- **HI (8/10):** ग्रुप को एक राय बनानी होगी: क्या किसी परिचित के बारे में सच बोलना बेहतर है या शांति बनाए रखने के लिए एक जरूरी झूठ को जारी रखना?
- **Hinglish (10/10):** Group ko ek consensus par pahunchna hoga: kya kisi jankar ke baare mein sach expose karna better hai ya shanti ke liye ek jhoot maintain rakhna?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Moral philosophy debates are boring and kill the mood', 'Too dry']`

### #209 — `gemv2_core_20k_wrong_answers_only_adult_2c81593be7` [Overall 7.93/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `funny` (['funny', 'mysterious']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Guess the bizarre personal item {player_name} keeps in their pocket based purely on their chaotic aura.
- **HI (8/10):** Galat jawab dein: Guess karein ki {player_name} ke pocket mein kaunsi ajeeb cheez hai, sirf unke chaotic aura ko dekh kar.
- **Hinglish (10/10):** Wrong answers only: Guess karo ki {player_name} ke pocket mein kaunsi bizarre personal item hai, sirf unke chaotic aura ke basis pe.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #210 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_03f5014528` [Overall 7.93/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `awkward` (['awkward', 'mysterious']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** If I had to hide a skeleton in your closet, the biggest clue that something was off would be that I suddenly started...
- **HI (7/10):** अगर मुझे तुम्हारी अलमारी में कोई कंकाल छुपाना होता, तो सबसे बड़ा संकेत ये होता कि मैंने अचानक से...
- **Hinglish (8/10):** Agar mujhe tumhari almari mein koi kankaal chupana hota, toh sabse bada sanket ye hota ki maine achanak se...
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too convoluted', 'Lacks immediate comedic payoff']`

### #211 — `gemv2_core_20k_would_you_rather_normal_2610dbb2ae` [Overall 7.87/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `would_you_rather` (`dilemma`) | `normal` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Would you rather speak in an unshakeable, fake foreign accent for a week or have to end every single sentence you speak with a random, loud animal sound?
- **HI (8/10):** क्या आप एक हफ्ते तक एक नकली विदेशी लहजे में बात करना चाहेंगे या अपनी हर बात के आखिर में एक अजीब और तेज जानवर की आवाज निकालना चाहेंगे?
- **Hinglish (10/10):** Kya aap ek hafte tak ek nakli videshi lehje mein baat karna chahenge ya apni har baat ke aakhir mein ek ajeeb aur tez jaanwar ki awaaz nikalna chahenge?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #212 — `gemv2_core_20k_friendship_test_normal_ed0a096adb` [Overall 7.87/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `friendship_test` (`preference`) | `normal` | Mood: `awkward` (['awkward', 'competitive']) | Concept: `friendship_test` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** What is the most 'overrated' polite social gesture that {player_name} secretly finds absolutely annoying?
- **HI (7/10):** वो कौन सा 'दिखावटी शिष्टाचार' है जिसे {player_name} अंदर ही अंदर ज़हर की तरह नापसंद करते हैं?
- **Hinglish (7/10):** Woh kaunsa 'dikhavati shishtachar' hai jise {player_name} andar hi andar zeher ki tarah naapasand karte hain?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'game_compatibility': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #213 — `gemv2_core_20k_never_have_i_ever_teen_47056e33dc` [Overall 7.87/10 | Min 5.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `never_have_i_ever` (`statement`) | `teen` | Mood: `funny` (['funny', 'savage']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever been fashionably unstable; debate that a common item of clothing is actually a sign of emotional instability like a lawyer.
- **HI (5/10):** मैंने कभी फैशन के नाम पर पागलपन नहीं किया; किसी कॉमन कपड़े को भावनात्मक अस्थिरता का संकेत साबित करो जैसे कोर्ट में वकील करता है।
- **Hinglish (9/10):** Never have I ever fashionably unstable nahi hua; kisi common clothing item ko emotional instability ka sign sabit karo jaise court mein lawyer karta hai.
- **Dimensions <9:** `{'entertainment_value': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 8, 'localization_quality': 5, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #214 — `gemv2_core_20k_hot_seat_teen_eae5dc944a` [Overall 7.87/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `hot_seat` (`hot_seat`) | `teen` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Nominate the player most likely to have a ghost folder of unsent, savage texts they almost sent to an ex.
- **HI (7/10):** उस खिलाड़ी का नाम लें जिसे लगता है कि उसके पास अपने एक्स को भेजने के लिए कुछ तीखे अनसेंड मैसेज का फोल्डर है।
- **Hinglish (9/10):** Us player ko nominate karo jo lagta hai ki apna ek hidden folder rakhta hai jisme ex ko bhejne wale savage messages hain.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'game_compatibility': 8, 'age_suitability': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #215 — `gemv2_core_20k_hot_seat_teen_98d8423a4c` [Overall 7.87/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `hot_seat` (`hot_seat`) | `teen` | Mood: `deep` (['deep', 'romantic']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Predict the automatic reaction your partner will have to a hypothetical scenario involving a stranger.
- **HI (8/10):** अनुमान लगाएं कि किसी अजनबी के साथ काल्पनिक स्थिति में आपके पार्टनर की क्या प्रतिक्रिया होगी।
- **Hinglish (10/10):** Predict karo ki tumhare partner ka automatic reaction kya hoga agar ek stranger ke sath hypothetical scenario ho.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'age_suitability': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too specific to couples', 'can cause genuine relationship friction', 'not fun for singles']`

### #216 — `gemv2_core_20k_never_have_i_ever_adult_c557e45ca0` [Overall 7.87/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `savage` (['savage', 'awkward']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `4` | Contact: `none` | Revised: `1`
- **EN (9/10):** Never have I ever had to brutally roast my partner's fashion sense because I couldn't be seen in public with them like that.
- **HI (7/10):** मुझे कभी अपने पार्टनर के फैशन सेंस की धज्जियां उड़ानी पड़ी हैं क्योंकि मैं उनके साथ बाहर नहीं जा सकता था।
- **Hinglish (9/10):** Mujhe kabhi apne partner ke fashion sense ko brutally roast karna pada hai, kyunki main unke saath waise bahar nahi ja sakta tha.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 7}` | **Adv Flags:** `['Too aggressive for a casual party setting', 'Likely to cause genuine conflict rather than fun']`

### #217 — `gemv2_core_20k_never_have_i_ever_adult_bd7390bb91` [Overall 7.87/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `romantic` (['romantic', 'funny']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever had something totally unexpected and embarrassing happen during an anniversary dinner.
- **HI (7/10):** मेरे साथ कभी सालगिरह के खाने पर कुछ ऐसा हुआ हो जो बिल्कुल अनचाहा और शर्मनाक था।
- **Hinglish (9/10):** Mere saath kabhi anniversary dinner par kuch aisa hua ho jo bilkul unexpected aur embarrassing tha.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too generic', 'Boring']`

### #218 — `gemv2_adult_relationship_5k_truth_or_dare_adult_6510a033e4` [Overall 7.87/10 | Min 5.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (romantic_dares_kissing) | `truth_or_dare` (`dare`) | `adult` | Mood: `romantic` (['romantic', 'spicy']) | Concept: `acting_performances` | Target: `PAIR` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** Perform a slow-motion re-enactment of your most flirtatious eye-contact moment with {partner_name} without blinking.
- **HI (8/10):** {partner_name} के साथ अपने सबसे रोमांटिक आई-कॉन्टैक्ट पल का स्लो-मोशन अभिनय करें, बिना पलकें झपकाए।
- **Hinglish (10/10):** {partner_name} ke saath apne flirtatious eye-contact moment ka slow-motion reenactment karo, bina blink kiye.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 6, 'originality': 6, 'cultural_relevance': 8, 'unpredictability': 5, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `["The 'no blinking' constraint is physically uncomfortable and kills the mood rather than enhancing it."]`

### #219 — `gemv2_adult_relationship_5k_most_likely_to_adult_0b7460f73e` [Overall 7.87/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `romantic` (['romantic', 'competitive']) | Concept: `couple_competitions` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to match {partner_name}'s reaction to finding a secret hidden room in their own house?
- **HI (9/10):** Kaun hai jo apne ghar mein ek secret room milne par {partner_name} ki reaction ko match kar payega?
- **Hinglish (10/10):** Kaun hai jo apne ghar mein ek secret room milne par {partner_name} ki reaction ko match kar payega?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `["Niche scenario that doesn't apply to most players"]`

### #220 — `gemv2_adult_relationship_5k_rapid_fire_adult_97dc94d891` [Overall 7.87/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `romantic` (['romantic', 'awkward']) | Concept: `relationship_chemistry` | Target: `COUPLE_VS_COUPLE` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** Couples, answer lightning-round questions about your partner's exes. Disagree? You must immediately perform a 'reconciliation dance' chosen by the other couple.
- **HI (8/10):** Couples, apne partner ke exes ke baare mein lightning-round questions ka jawab do. Agar disagree kiya, toh doosre couple dwara chuna gaya 'reconciliation dance' karo.
- **Hinglish (9/10):** Couples, apne partner ke exes ke baare mein lightning-round questions ka jawab do. Agar disagree kiya, toh doosre couple dwara chuna gaya 'reconciliation dance' karo.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'age_suitability': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Asking about exes in a group setting is a recipe for genuine conflict, not fun', "The 'reconciliation dance' is a cliché filler mechanic"]`

### #221 — `gemv2_adult_relationship_5k_rapid_fire_adult_de4489b220` [Overall 7.87/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `quick_thinking` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Name as many relationship red flags as possible before the timer goes off. The next person must use your last red flag in a pickup line.
- **HI (8/10):** Timer khatam hone se pehle jitne ho sake utne relationship red flags ginao. Agle insaan ko tumhare last red flag ka use karke ek pickup line bolni hogi.
- **Hinglish (9/10):** Timer khatam hone se pehle jitne ho sake utne relationship red flags ginao. Agle insaan ko tumhare last red flag ka use karke ek pickup line bolni hogi.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'age_suitability': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 8, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #222 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_14576116e5` [Overall 7.87/10 | Min 6.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** You can tell I am trying to hide my nervousness on a first date because I start talking exclusively about...
- **HI (8/10):** आपको पता चल जाएगा कि मैं पहली डेट पर घबराहट छुपाने की कोशिश कर रहा हूँ क्योंकि मैं सिर्फ... के बारे में बात करने लगता हूँ।
- **Hinglish (9/10):** Aapko pata chal jayega ki main pehli date par ghabrahat chupane ki koshish kar raha hoon kyunki main sirf... ke baare mein baat karne lagta hoon.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'game_compatibility': 8, 'relationship_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #223 — `gemv2_core_20k_would_you_rather_normal_3eea2a1c59` [Overall 7.8/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `would_you_rather` (`dilemma`) | `normal` | Mood: `nostalgic` (['nostalgic', 'mysterious']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Would you rather have a memory that is actually a fake movie scene from your childhood or a real childhood memory that everyone insists is a lie?
- **HI (8/10):** क्या आप एक ऐसी याद रखना चाहेंगे जो दरअसल बचपन की फिल्म का सीन है या कोई ऐसी सच्ची याद जिसे सब झूठ मानते हैं?
- **Hinglish (10/10):** Kya aap ek aisi memory rakhna chahenge jo actually aapke childhood ki koi fake movie scene hai, ya koi real childhood memory jise baaki sab log jhoot maante hain?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 8, 'originality': 8, 'game_compatibility': 7, 'relationship_relevance': 7, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['too abstract', 'not fun for a party setting']`

### #224 — `gemv2_core_20k_two_truths_and_a_lie_normal_2cd13bf4da` [Overall 7.8/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `two_truths_and_a_lie` (`theme`) | `normal` | Mood: `nostalgic` (['nostalgic', 'awkward']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Show three 'souvenirs' of your personality from age 18. Two define who you were, one is a stolen item from a friend you copied for your identity.
- **HI (8/10):** 18 साल की उम्र की तीन चीजें दिखाएं जो आपकी पहचान थीं। दो असली हैं, और एक आपने किसी दोस्त से चुराई थी ताकि आप उनके जैसा दिख सकें।
- **Hinglish (9/10):** 18 saal ki umr ki teen cheezein dikhao jo tumhari pehchan thi. Do asli hain, aur ek tumne kisi dost se churai thi taaki tum unke jaisa dikh sako.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Requires physical objects that people rarely have on hand.', "The 'stolen item' premise is weirdly specific and potentially uncomfortable."]`

### #225 — `gemv2_core_20k_hot_seat_teen_0cc878d29b` [Overall 7.8/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `hot_seat` (`hot_seat`) | `teen` | Mood: `deep` (['deep', 'nostalgic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Identify the vibe-shift moment of the night so far—the exact second the mood changed in the room.
- **HI (7/10):** बताएं कि आज रात कब माहौल बदला था—वह सटीक पल जब कमरे की वाइब बिल्कुल बदल गई।
- **Hinglish (10/10):** Aaj raat ka wo vibe-shift moment identify karo—wo exact second jab room ka mood change ho gaya tha.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 7, 'intensity_accuracy': 8}` | **Adv Flags:** `['Too meta', 'kills the mood', 'requires too much analytical effort for a party']`

### #226 — `gemv2_core_20k_wrong_answers_only_teen_b7fcc9f018` [Overall 7.8/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `funny` (['funny', 'nostalgic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Stuck in an elevator for 48 hours; assign roles and justify them using only pop culture references from 2005.
- **HI (9/10):** Sirf galat jawab den: Lift mein 48 ghante ke liye phas gaye; roles banto aur 2005 ke pop culture references se justify karo.
- **Hinglish (10/10):** Sirf galat jawab den: Lift mein 48 ghante ke liye phas gaye; sabko roles do aur 2005 ke pop culture references se justify karo.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 7, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `['Pop culture references from 2005 are too niche for a general teen audience']`

### #227 — `gemv2_core_20k_finish_the_sentence_teen_41814c72b2` [Overall 7.8/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `nostalgic` (['nostalgic', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** The specific vibe of our friend group during finals week can be accurately described as...
- **HI (9/10):** फाइनल एग्जाम्स के दौरान हमारे दोस्तों के ग्रुप का जो माहौल होता है, उसे ऐसे कह सकते हैं...
- **Hinglish (10/10):** Final exams ke dauran hamare doston ke group ka jo mahaul hota hai, use aise keh sakte hain...
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too academic/boring', "Lacks the 'chaotic' energy needed for a party"]`

### #228 — `gemv2_core_20k_truth_or_dare_adult_feeb07284d` [Overall 7.8/10 | Min 6.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `mysterious` (['mysterious', 'competitive']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Analyze the group dynamics and name who here would be the absolute last person standing in a high-stakes ethical standoff.
- **HI (7/10):** ग्रुप की बनावट को देखें और बताएं कि यहां कौन सा व्यक्ति एक कठिन नैतिक लड़ाई में अंत तक टिका रहेगा।
- **Hinglish (10/10):** Group dynamics analyze karo aur batao ki yahan kaunsa insaan hai jo ek high-stakes ethical fight mein sabse end tak tika rahega.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #229 — `gemv2_core_20k_truth_or_dare_adult_d71cebb4c3` [Overall 7.8/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `deep` (['deep', 'nostalgic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** {player_name}, recount the specific moment you realized you had lost your innocence regarding a social expectation.
- **HI (8/10):** {player_name}, वह पल बताएं जब आपको एहसास हुआ कि आपने एक सामाजिक अपेक्षा के प्रति अपनी मासूमियत खो दी है।
- **Hinglish (10/10):** {player_name}, woh specific moment recount karo jab tumhe realise hua ki tumne social expectation ke mamle mein apni innocence kho di hai.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too serious and therapeutic for a party game', 'Lacks playfulness']`

### #230 — `gemv2_core_20k_never_have_i_ever_adult_4b4aa0a7e6` [Overall 7.8/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever watched two people on a date and felt second-hand embarrassment from how cringey they were.
- **HI (8/10):** मैंने कभी किसी को डेट पर देखकर इतनी शर्म महसूस की हो कि मुझे खुद अजीब लगा हो।
- **Hinglish (9/10):** Never have I ever kisi ko date par dekh kar itna awkward feel kiya ho ki mujhe khud sharam aa gayi.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'game_compatibility': 8, 'relationship_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Passive observation rather than personal action', 'Boring']`

### #231 — `gemv2_core_20k_wrong_answers_only_adult_b5937b4d16` [Overall 7.8/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (funny_adult) | `wrong_answers_only` (`wrong_answer`) | `adult` | Mood: `funny` (['funny', 'savage']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Perform a dramatic monologue as an inanimate object in this room that is deeply offended by the players' lifestyle choices.
- **HI (8/10):** Galat jawab dein: Is kamre ki kisi cheez ki tarah dramatic monologue karein, jo players ki lifestyle choices se bahut offended hai.
- **Hinglish (10/10):** Wrong answers only: Is room mein padi kisi object ki tarah ek dramatic monologue perform karo, jo players ke lifestyle choices se deeply offended hai.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 8, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 7, 'cultural_relevance': 7, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too much acting required', 'Can easily become cringey rather than funny']`

### #232 — `gemv2_adult_relationship_5k_most_likely_to_adult_28d4a6d7be` [Overall 7.8/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `funny` (['funny', 'competitive']) | Concept: `social_observations` | Target: `TEAM` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to be the 'fixer' in a team during a zombie apocalypse and survive because of it?
- **HI (9/10):** Kaun hai jo zombie apocalypse mein team ka 'fixer' banega aur apni isi aadat se survive karega?
- **Hinglish (10/10):** Kaun hai jo zombie apocalypse mein team ka 'fixer' banega aur apni isi aadat se survive karega?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Zombie apocalypse themes are overdone and boring']`

### #233 — `gemv2_adult_relationship_5k_most_likely_to_adult_15bb3f79a0` [Overall 7.8/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `wholesome` (['wholesome', 'icebreaker']) | Concept: `hidden_information` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who is most likely to write the most observant and positive 'unspoken' fact about someone else in the room?
- **HI (9/10):** Kaun hai jo room mein kisi aur ke baare mein sabse positive aur observant baat likhega?
- **Hinglish (10/10):** Kaun hai jo room mein kisi aur ke baare mein sabse observant aur positive 'unspoken' fact likhega?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #234 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_055b22ee3c` [Overall 7.8/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** The moment I realized my outfit was completely wrong for the occasion was when I saw everyone else...
- **HI (8/10):** जिस पल मुझे एहसास हुआ कि मेरा कपड़े उस मौके के हिसाब से गलत हैं, वो तब था जब मैंने बाकी सबको...
- **Hinglish (9/10):** Jis pal mujhe ehsaas hua ki mere kapde us mauke ke hisab se galat hain, woh tab tha jab maine baaki sabko...
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'game_compatibility': 8, 'relationship_relevance': 7, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #235 — `gemv2_core_20k_truth_or_dare_normal_c78ca03b1c` [Overall 7.73/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `funny` (['funny', 'competitive']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Predict how your partner would handle an awkward social encounter; if you get it wrong, you both sit on the floor for the rest of the round.
- **HI (8/10):** अनुमान लगाएं कि आपका पार्टनर किसी अजीब सामाजिक स्थिति को कैसे संभालेगा। गलत होने पर, दोनों को बाकी राउंड के लिए फर्श पर बैठना होगा।
- **Hinglish (9/10):** Predict karo ki tumhara partner kisi awkward social encounter ko kaise handle karega. Agar galat huye, toh dono ko baki round ke liye floor pe baithna padega.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 7, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 6}` | **Adv Flags:** `None`

### #236 — `gemv2_core_20k_most_likely_to_normal_27af6145d7` [Overall 7.73/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `most_likely_to` (`nomination`) | `normal` | Mood: `funny` (['funny', 'mysterious']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Who is most likely to become a local conspiracy theorist and obsess over the weirdest topic?
- **HI (7/10):** कौन अपने इलाके का सबसे बड़ा षड्यंत्रकारी बनेगा और सबसे अजीब टॉपिक पर पागलपन करेगा?
- **Hinglish (9/10):** Kaun local conspiracy theorist ban jayega aur sabse weird topic par obsess karega?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `['cliché', 'predictable']`

### #237 — `gemv2_core_20k_would_you_rather_normal_d8f2b8fa7f` [Overall 7.73/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `would_you_rather` (`dilemma`) | `normal` | Mood: `chaotic` (['chaotic', 'mysterious']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Would you rather have a permanent, mysterious notification on your phone that you can't click or have a song playing in your head that you can't stop?
- **HI (8/10):** क्या आप अपने फोन पर एक रहस्यमयी नोटिफिकेशन चाहेंगे जिसे आप हटा नहीं सकते या अपने दिमाग में एक ऐसा गाना जो कभी बंद न हो?
- **Hinglish (10/10):** Kya aap apne phone par ek mysterious notification chahenge jise aap click nahi kar sakte, ya phir dimaag mein ek aisa gaana jo kabhi band hi na ho?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 7, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['boring', 'low-stakes', 'lacks social friction']`

### #238 — `gemv2_core_20k_two_truths_and_a_lie_normal_4074599b22` [Overall 7.73/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `two_truths_and_a_lie` (`theme`) | `normal` | Mood: `nostalgic` (['nostalgic', 'mysterious']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Describe three wild anecdotes from a 'lost year' in your life. Two stories actually happened, while one is an elaborate fabrication of a life path you almost took but never did.
- **HI (8/10):** अपनी जिंदगी के किसी 'खोए हुए साल' से जुड़े तीन धमाकेदार किस्से सुनाएं। दो सच हैं, जबकि एक आपकी किसी और जिंदगी की मनगढ़ंत कहानी है।
- **Hinglish (9/10):** Apni life ke kisi 'khoye hue saal' se jude teen dhamakedar kisse sunao. Do sach hain, jabki ek tumhari kisi aur life ki man-gadhant kahani hai.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #239 — `gemv2_core_20k_two_truths_and_a_lie_normal_9048c9132b` [Overall 7.73/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `two_truths_and_a_lie` (`theme`) | `normal` | Mood: `icebreaker` (['icebreaker', 'nostalgic']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Mention three social rituals you observed growing up. Two are authentic family traditions, while one is a weird ritual you hallucinated just to fit in.
- **HI (7/10):** बचपन में देखे गए तीन सामाजिक रिवाजों के बारे में बताएं। दो असली पारिवारिक परंपराएं हैं, और एक रिवाज जिसे आपने बस भीड़ में घुलने-मिलने के लिए बना लिया था।
- **Hinglish (8/10):** Bachpan mein dekhe gaye teen samajik rivaazon ke baare mein batao. Do asli parivarik paramparayein hain, aur ek rivaaz jise tumne bas bheed mein ghulne-milne ke liye bana liya tha.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `["The concept of 'hallucinated rituals' is confusing and socially awkward to explain.", 'Too abstract for an icebreaker.']`

### #240 — `gemv2_core_20k_two_truths_and_a_lie_normal_04ccaac243` [Overall 7.73/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `two_truths_and_a_lie` (`theme`) | `normal` | Mood: `nostalgic` (['nostalgic', 'deep']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** State three things you predicted about your future while in school. Two are real misguided dreams, one is a cynical lie you told to sound older.
- **HI (7/10):** स्कूल में रहते हुए भविष्य के बारे में की गई तीन भविष्यवाणियां बताएं। दो सच के गलत सपने हैं, एक झूठ जो आपने बस बड़े दिखने के लिए बोला था।
- **Hinglish (8/10):** School mein rehte hue bhavishya ke baare mein ki gayi teen bhavishyavaniyan batao. Do sach ke galat sapne hain, ek jhoot jo tumne bas bade dikhne ke liye bola tha.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #241 — `gemv2_core_20k_truth_or_dare_teen_1a41960184` [Overall 7.73/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `mysterious` (['mysterious', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Start a story about a heist where every player must include one absurdly mundane item as the key to the vault. The final player reveals if it succeeded.
- **HI (8/10):** एक डकैती की कहानी शुरू करो जहाँ हर खिलाड़ी को तिजोरी खोलने के लिए कोई फालतू सी चीज का इस्तेमाल करना है। आखिरी खिलाड़ी बताएगा कि डकैती कामयाब हुई या नहीं।
- **Hinglish (9/10):** Ek heist ki story start karo jahan har player ko ek absurdly mundane item ko vault ki key ki tarah add karna hai. Final player reveal karega ki heist success thi ya blunder.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 8, 'originality': 8, 'mood_accuracy': 8, 'game_compatibility': 7, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['cliché', 'boring', 'too slow-paced']`

### #242 — `gemv2_core_20k_never_have_i_ever_teen_6a3312d4e7` [Overall 7.73/10 | Min 6.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `never_have_i_ever` (`statement`) | `teen` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever made up a fake identity; convince a friend that you are on a secret mission while stuck in an awkward situation.
- **HI (6/10):** मैंने कभी झूठी पहचान नहीं बनाई; अपने दोस्त को यकीन दिलाओ कि तुम किसी गुप्त मिशन पर हो और अभी एक अजीब स्थिति में फँसे हो।
- **Hinglish (9/10):** Never have I ever fake identity nahi banayi; kisi friend ko convince karo ki tum secret mission par ho jabki tum awkward situation mein ho.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 8, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 6, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #243 — `gemv2_core_20k_wrong_answers_only_teen_10676b0c42` [Overall 7.73/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: You are the intern, guess the project's goal just by watching the chaotic and cryptic hand gestures of your team.
- **HI (8/10):** Sirf galat jawab den: Tum intern ho, bas apni team ke ajeeb aur uljhe hue haathon ke ishaaron ko dekhkar project ka maqsad guess karo.
- **Hinglish (10/10):** Sirf galat jawab den: Tum intern ho, bas apni team ke chaotic aur cryptic gestures ko dekhkar project ka goal guess karo.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too abstract', 'Hard to execute without props or context']`

### #244 — `gemv2_core_20k_wrong_answers_only_teen_25374e5aca` [Overall 7.73/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `funny` (['funny', 'icebreaker']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Wrong answers only: Prove you have a useless talent like folding a fitted sheet, then give a live demonstration using office supplies.
- **HI (9/10):** Sirf galat jawab den: Saabit karo ki tumhare paas koi bekar talent hai jaise sheet fold karna, fir office ki cheezon se demo dikhao.
- **Hinglish (10/10):** Sirf galat jawab den: Saabit karo ki tumhare paas koi useless talent hai jaise fitted sheet fold karna, fir office supplies use karke demo dikhao.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 6, 'intensity_accuracy': 7}` | **Adv Flags:** `['Impractical', 'Boring', 'Requires props not usually available']`

### #245 — `gemv2_core_20k_finish_the_sentence_teen_38fed2a4bc` [Overall 7.73/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `chaotic` (['chaotic', 'awkward']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** The way {player_name} tries to act cool when they are clearly panicking inside is by...
- **HI (9/10):** जब {player_name} अंदर से पूरी तरह घबराए होते हैं, तो कूल दिखने के लिए वो अक्सर...
- **Hinglish (10/10):** Jab {player_name} andar se poori tarah ghabraaye hote hain, toh cool dikhne ke liye wo aksar...
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 6, 'intensity_accuracy': 7}` | **Adv Flags:** `['too personal/mean-spirited', 'risks genuine social friction']`

### #246 — `gemv2_core_20k_truth_or_dare_adult_9979e1e0d9` [Overall 7.73/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (bold_personal) | `truth_or_dare` (`truth`) | `adult` | Mood: `spicy` (['spicy', 'deep']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (10/10):** Debate: What defines a person's soul more accurately—the books displayed on their shelf or the apps hidden inside their phone's 'private' folder?
- **HI (8/10):** बहस करें: इंसान की रूह का असली आईना क्या है—उनकी शेल्फ पर सजी किताबें या उनके फोन के 'प्राइवेट' फोल्डर में छिपी एप्स?
- **Hinglish (9/10):** Debate karo: Insaan ki rooh ka asli aina kya hai—unki shelf par saji books ya unke phone ke 'private' folder mein chhipi apps?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 7, 'game_compatibility': 8, 'relationship_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too philosophical and dry for a party', 'Invades privacy in an uncomfortable way', 'Sounds like a generic icebreaker question']`

### #247 — `gemv2_core_20k_rapid_fire_adult_88bb989b3d` [Overall 7.73/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `competitive` (['competitive', 'reckless']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (10/10):** Build a 'Tower of Ego' using items from your bags. Teams, pitch why yours is superior or carry the winners' tower!
- **HI (8/10):** अपने बैग में रखी चीजों से 'ईगो की मीनार' बनाओ। टीमें, बताओ कि तुम्हारी मीनार बेहतर क्यों है वरना हारने वाली टीम विजेताओं की मीनार उठाएगी!
- **Hinglish (9/10):** Apne bag mein rakhi cheezon se 'Ego ki meenaar' banao. Teams, batao ki tumhari meenaar behtar kyun hai warna haarne wali team jeetne walon ki meenaar uthayegi!
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 7, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `['Digging through bags is a momentum killer', 'Too much physical setup for a party game']`

### #248 — `gemv2_adult_relationship_5k_truth_or_dare_adult_192509caa0` [Overall 7.73/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (romantic_dares_kissing) | `truth_or_dare` (`dare`) | `adult` | Mood: `funny` (['funny', 'spicy']) | Concept: `improvisation` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** You are a high-end bartender, and the player is hitting on you with their worst pickup lines. You must stay stoic, but if you blush, you have to serve them a 'penalty' drink.
- **HI (8/10):** आप एक हाई-एंड बारटेंडर हैं और दूसरा खिलाड़ी आपको घटिया पिकअप लाइन्स से इम्प्रेस करने की कोशिश कर रहा है। आपको सख्त बने रहना है, लेकिन अगर आप शर्माए, तो उन्हें पेनल्टी ड्रिंक पिलानी होगी।
- **Hinglish (9/10):** tum ek high-end bartender ho aur player tumhe apni worst pickup lines se impress karne ki koshish kar raha hai. Tumhe stoic rehna hai, par agar tum blush kiye, toh tumhe unhe ek 'penalty' drink pilani hogi.
- **Dimensions <9:** `{'entertainment_value': 8, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 7, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #249 — `gemv2_adult_relationship_5k_most_likely_to_adult_52ee1c2a3f` [Overall 7.73/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `savage` (['savage', 'funny']) | Concept: `friendly_roasting` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who is most likely to be acquitted by a jury of their peers for the social crime of being chronically late to every single life event?
- **HI (8/10):** किसे इस 'सोशल क्राइम' के लिए एक जूरी बरी कर देगी कि वो हर ज़रूरी इवेंट में हमेशा लेट पहुँचते हैं?
- **Hinglish (9/10):** Kaun hai jise is social crime ke liye jury maaf kar degi ki woh har important event mein hamesha late pahunchte hain?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #250 — `gemv2_adult_relationship_5k_finish_the_sentence_adult_a486889799` [Overall 7.73/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `adult_relationship_5k` (relationship_compatibility) | `finish_the_sentence` (`sentence`) | `adult` | Mood: `romantic` (['romantic', 'funny', 'nostalgic']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Ten years from now, the petty, irrational habit we will still be fighting about is...
- **HI (8/10):** दस साल बाद भी, वो कौन सी छोटी और बेतुकी आदत है जिसके लिए हम आज भी लड़ रहे होंगे...
- **Hinglish (10/10):** Das saal baad bhi, woh kaun si chhoti aur betuki aadat hai jiske liye hum aaj bhi lad rahe honge...
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #251 — `gemv2_core_20k_truth_or_dare_normal_b6f195a9e8` [Overall 7.67/10 | Min 6.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `funny` (['funny', 'competitive']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Debate which historical figure would be the most annoying roommate, while constantly apologizing and conceding points to your opponent.
- **HI (8/10):** बहस करें कि कौन सा ऐतिहासिक व्यक्ति सबसे बुरा रूममेट होगा, लेकिन हर बात पर अपने प्रतिद्वंद्वी से माफी मांगें और उनकी बात मानें।
- **Hinglish (9/10):** Debate karo ki kaunsa historical figure sabse annoying roommate hoga, lekin har point pe apne opponent se sorry bolo aur unki baat maano.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 7, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 6}` | **Adv Flags:** `None`

### #252 — `gemv2_core_20k_truth_or_dare_teen_c62b47e6ae` [Overall 7.67/10 | Min 6.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `reckless` (['reckless', 'competitive']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Argue that a completely useless accessory is the ultimate status symbol. Your partner must aggressively interject with counter-intel.
- **HI (8/10):** बहस करो कि एक बेकार सी एक्सेसरी कैसे सबसे बड़ा स्टेटस सिंबल है। तुम्हारे पार्टनर को आक्रामक तरीके से काउंटर-तर्क देने होंगे।
- **Hinglish (9/10):** Argue karo ki ek useless accessory asal mein decade ka ultimate status symbol hai. Partner ko aggressively 'counter-intel' ke saath beech mein interject karna hoga.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 8}` | **Adv Flags:** `None`

### #253 — `gemv2_core_20k_truth_or_dare_teen_a57c19a407` [Overall 7.67/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `reckless` (['reckless', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Write down a 'secret talent' that is impressively useless. Present it to the group like it's a resume skill. The group bets on its truth.
- **HI (8/10):** एक ऐसा 'सीक्रेट टैलेंट' लिखो जो बिल्कुल बेकार हो। इसे ऐसे पेश करो जैसे वो कोई रिज्यूमे स्किल हो। ग्रुप शर्त लगाएगा कि ये सच है या नहीं।
- **Hinglish (9/10):** Ek 'secret talent' likho jo impressively useless ho. Ise group ko aise present karo jaise resume ki koi skill ho. Group bet karega ki talent true hai ya nahi.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #254 — `gemv2_core_20k_never_have_i_ever_adult_1b8c552756` [Overall 7.67/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `romantic` (['romantic', 'awkward']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever acted 'too cool' to hide the fact that I was actually super nervous on a date.
- **HI (8/10):** मैंने कभी डेट पर घबराहट छुपाने के लिए बहुत ज़्यादा कूल बनने की एक्टिंग की हो।
- **Hinglish (9/10):** Never have I ever date par ghabrahat chhupane ke liye bahut zyada cool banne ki acting ki ho.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too soft', "Not a 'Never have I ever' style confession"]`

### #255 — `gemv2_core_20k_hot_seat_adult_66b5c688df` [Overall 7.67/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (awkward_confessions) | `hot_seat` (`hot_seat`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Confess to the most elaborate, utterly pointless lie you maintained for weeks just to escape a five-minute awkward conversation with a random acquaintance.
- **HI (7/10):** उस सबसे बेतुके और लंबे झूठ का खुलासा करें जिसे आपने सिर्फ एक छोटी सी ऑकवर्ड बातचीत से बचने के लिए हफ्तों तक कायम रखा।
- **Hinglish (8/10):** Us sabse betuke aur lambe jhooth ka khulasa karo jise aapne sirf ek choti si awkward baat-cheet se bachne ke liye hafton tak kayam rakha.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #256 — `gemv2_adult_relationship_5k_rapid_fire_adult_4f8deff49a` [Overall 7.67/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `romantic` (['romantic', 'deep']) | Concept: `playful_debates` | Target: `SUBGROUP` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Debate: Single life vs. Mediocre relationship. You can only use movie quotes to make your points. Let the audience judge the winner.
- **HI (8/10):** Debate: Single life vs. Mediocre relationship. Apni baat kehne ke liye sirf movie quotes ka istemal karo. Audience ko winner choose karne do.
- **Hinglish (9/10):** Debate: Single life vs. Mediocre relationship. Apni baat kehne ke liye sirf movie quotes ka istemal karo. Audience ko winner choose karne do.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Movie quote debates are a tired trope and rarely result in actual laughter']`

### #257 — `gemv2_adult_relationship_5k_would_you_rather_adult_cbf6de25b9` [Overall 7.67/10 | Min 6.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (bold_relationship_questions) | `would_you_rather` (`dilemma`) | `adult` | Mood: `romantic` (['romantic', 'icebreaker']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Would you rather go on a blindfolded date where your partner picks the food or a silent date where you only communicate through notes?
- **HI (8/10):** क्या आप आंखों पर पट्टी बांधकर डेट पर जाना चाहेंगे जहाँ आपका पार्टनर खाना चुने या ऐसी शांत डेट जहाँ आप केवल लिखकर बात करें?
- **Hinglish (9/10):** Would you rather ek blindfolded date par jana chahenge jahan partner khana chune ya ek silent date jahan bas notes se baat ho?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #258 — `gemv2_adult_relationship_5k_would_you_rather_adult_8acaf30e16` [Overall 7.67/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (bold_relationship_questions) | `would_you_rather` (`dilemma`) | `adult` | Mood: `deep` (['deep', 'savage']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Would you rather have a partner who is terrible at secrets or a partner who keeps everything inside?
- **HI (8/10):** क्या आप ऐसा पार्टनर चाहेंगे जो राज रखने में बहुत बुरा हो या ऐसा पार्टनर जो सब कुछ अपने अंदर दबा कर रखता हो?
- **Hinglish (9/10):** Would you rather aisa partner chahenge jo secrets rakhne mein bura ho ya aisa jo sab kuch andar daba ke rakhe?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['boring', 'cliché']`

### #259 — `gemv2_core_20k_two_truths_and_a_lie_normal_0b786529ad` [Overall 7.6/10 | Min 6.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `two_truths_and_a_lie` (`theme`) | `normal` | Mood: `icebreaker` (['icebreaker', 'nostalgic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `1`
- **EN (9/10):** Name three 'secret identities' you cultivated in school or college. Two are based on real nicknames, one is a persona you wish you had the guts to adopt back then.
- **HI (7/10):** स्कूल या कॉलेज के समय की तीन 'सीक्रेट आइडेंटिटी' बताएं। दो असली निकनेम पर आधारित हैं, और एक वह व्यक्तित्व है जो आप बनना चाहते थे पर हिम्मत नहीं हुई।
- **Hinglish (8/10):** School ya college ke samay ki teen 'secret identity' batao. Do asli nickname par aadharit hain, aur ek woh vyaktitva hai jo tum banna chahte the par himmat nahi hui.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 6}` | **Adv Flags:** `None`

### #260 — `gemv2_core_20k_truth_or_dare_teen_0f33951eb1` [Overall 7.6/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `mysterious` (['mysterious', 'competitive']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** One person hides a secret motive (like getting everyone to leave). The group must deduce it through leading questions.
- **HI (8/10):** एक व्यक्ति अपना सीक्रेट मकसद छुपाता है (जैसे सबको भगाना)। बाकी लोगों को सवाल पूछकर इसका पता लगाना है।
- **Hinglish (9/10):** Ek person secret motive hide karta hai (jaise sabko ghar bhejna). Baaki log leading questions pooch kar motive deduce karenge. Agar group fail hua, toh player power keep karega.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['cliché', 'too similar to Mafia/Werewolf']`

### #261 — `gemv2_core_20k_never_have_i_ever_teen_f6b1958c22` [Overall 7.6/10 | Min 7.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `never_have_i_ever` (`statement`) | `teen` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever been stuck in a bathroom; predict how your partner would handle being trapped with a celebrity and act out the conversation.
- **HI (8/10):** मैं कभी बाथरूम में नहीं फँसा; अंदाज़ा लगाओ कि तुम्हारा पार्टनर किसी सेलिब्रिटी के साथ फँसने पर क्या करेगा और उसे एक्ट करके दिखाओ।
- **Hinglish (9/10):** Never have I ever bathroom mein stuck nahi hua; guess karo partner kisi celeb ke saath stuck ho jaye toh kya karega aur wo conversation act karo.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Predicting partner behavior is a tired trope.', 'Acting out a conversation with a celebrity is too abstract and lacks immediate comedic payoff.']`

### #262 — `gemv2_core_20k_never_have_i_ever_adult_36ed4c9a91` [Overall 7.6/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `romantic` (['romantic', 'nostalgic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever realized I had a crush based on something as small as the way they smell.
- **HI (8/10):** मुझे कभी किसी की खुशबू से एहसास हुआ हो कि मुझे उन पर क्रश हो गया है।
- **Hinglish (9/10):** Mujhe kabhi kisi ki smell se ehsaas hua ho ki mujhe un par crush ho gaya hai.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 7, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too soft for a party game', 'Lacks conflict']`

### #263 — `gemv2_adult_relationship_5k_rapid_fire_adult_8dee6d05fa` [Overall 7.6/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** {player_name} and {target_name}, act like you're rich at a wedding while holding a kitchen utensil as if it were a luxury item. Keep the charade going!
- **HI (8/10):** {player_name} aur {target_name}, ek shaadi mein aise act karo jaise aap ameer ho, par ek kitchen utensil ko luxury item samajh kar pakdo. Acting jaari rakho!
- **Hinglish (9/10):** {player_name} aur {target_name}, ek shaadi mein aise act karo jaise aap ameer ho, par ek kitchen utensil ko luxury item samajh kar pakdo. Acting jaari rakho!
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #264 — `gemv2_core_20k_truth_or_dare_normal_376250a98e` [Overall 7.53/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`dare`) | `normal` | Mood: `funny` (['funny', 'savage']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Adopt a hidden villain personality trait for ten minutes without getting caught; if the group catches you, perform a ridiculous public challenge.
- **HI (8/10):** अगले दस मिनट तक एक 'विलेन' वाला बर्ताव अपनाएं बिना पकड़े गए। अगर ग्रुप ने पकड़ लिया, तो आपको एक अजीब सा चैलेंज पूरा करना होगा।
- **Hinglish (9/10):** Agale 10 minute tak villain wala attitude maintain karo bina pakde gaye. Agar group ne pakad liya, toh tumhe ek ridiculous challenge complete karna padega.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 6, 'mood_accuracy': 7, 'game_compatibility': 8, 'relationship_relevance': 7, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Ten minutes is way too long for a party game', 'Hard to track and kills the momentum']`

### #265 — `gemv2_core_20k_truth_or_dare_teen_d99b2a564b` [Overall 7.53/10 | Min 6.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `truth_or_dare` (`truth`) | `teen` | Mood: `mysterious` (['mysterious', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** You are assigned a secret trigger word to bait others into saying. If you get caught using your own word, you must reveal a minor personal contradiction.
- **HI (8/10):** तुम्हें एक सीक्रेट शब्द दिया जाएगा जिसे तुम्हें दूसरों से बुलवाना है। अगर तुम खुद अपना शब्द बोलते पकड़े गए, तो तुम्हें अपनी एक छोटी सी विरोधाभासी बात बतानी होगी।
- **Hinglish (9/10):** Tumhe ek secret trigger word assign kiya jayega jise tumhe baaki sabse conversation mein bulwana hai. Agar tum khud apna word use karte pakde gaye, toh tumhe apni ek minor personal contradiction reveal karni padegi.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #266 — `gemv2_core_20k_hot_seat_teen_780b57e878` [Overall 7.53/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `hot_seat` (`hot_seat`) | `teen` | Mood: `deep` (['deep', 'savage']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** If the group had to permanently banish one common social behavior, what would go and why?
- **HI (8/10):** अगर समूह को किसी एक सामान्य सामाजिक आदत को हमेशा के लिए खत्म करना हो, तो वह क्या होगी और क्यों?
- **Hinglish (10/10):** Agar group ko koi ek common social behavior hamesha ke liye banish karna ho, toh wo kya hoga aur kyun?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Boring', 'feels like a classroom discussion', 'lacks savage or mysterious energy']`

### #267 — `gemv2_core_20k_hot_seat_teen_49c56eb48a` [Overall 7.53/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `hot_seat` (`hot_seat`) | `teen` | Mood: `deep` (['deep', 'awkward']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** If you had to delete one personality trait to become more successful, which would go?
- **HI (8/10):** अगर आपको सफल होने के लिए अपनी कोई एक आदत या स्वभाव छोड़ना पड़े, तो वह क्या होगा?
- **Hinglish (10/10):** Agar tumhein successful banne ke liye apna ek personality trait delete karna pade, toh wo kaunsa hoga?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too heavy', 'sounds like a job interview question', 'kills the party vibe']`

### #268 — `gemv2_adult_relationship_5k_rapid_fire_adult_77c5baedb1` [Overall 7.53/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `competitive` (['competitive', 'chaotic']) | Concept: `couple_competitions` | Target: `COUPLE_VS_COUPLE` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** {couple_1_player_1} and {couple_1_player_2}, trace a complex shape on your partner's back while the other guesses, but recite your most embarrassing childhood nickname while doing it.
- **HI (8/10):** {couple_1_player_1} aur {couple_1_player_2}, ek dusre ki peeth par complex shape draw karo aur guess karo, par karte waqt apna sabse embarrassing bachpan ka nickname zor se bolo.
- **Hinglish (9/10):** {couple_1_player_1} aur {couple_1_player_2}, ek dusre ki peeth par complex shape draw karo aur guess karo, par karte waqt apna sabse embarrassing bachpan ka nickname zor se bolo.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Physical touch requirements are often uncomfortable in party settings', 'The task is physically awkward and lacks genuine entertainment value']`

### #269 — `gemv2_adult_relationship_5k_rapid_fire_adult_3f2dcc783c` [Overall 7.53/10 | Min 7.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `competitive` (['competitive', 'chaotic']) | Concept: `team_competitions` | Target: `TEAM` | Intensity: `5` | Contact: `none` | Revised: `0`
- **EN (9/10):** Teams, draw a 'perfect partner' on the whiteboard while blindfolded. Watch out for the opposing team's shouting sabotage commands that you must follow.
- **HI (8/10):** Teams, blindfold pehen kar whiteboard par 'perfect partner' draw karo. Dusri team ke 'sabotage commands' se bach kar raho, jinhe aapko follow karna hi hoga.
- **Hinglish (9/10):** Teams, blindfold pehen kar whiteboard par 'perfect partner' draw karo. Dusri team ke 'sabotage commands' se bach kar raho, jinhe aapko follow karna hi hoga.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 7, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 8, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #270 — `gemv2_core_20k_most_likely_to_normal_78b9d1e495` [Overall 7.47/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `most_likely_to` (`nomination`) | `normal` | Mood: `funny` (['funny', 'competitive']) | Concept: `real_life_social_situations` | Target: `TEAM` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Who is most likely to search for the most embarrassing things on the internet when they think no one is watching?
- **HI (8/10):** कौन जब ये सोचेगा कि कोई नहीं देख रहा, तो इंटरनेट पर सबसे शर्मनाक चीजें सर्च करेगा?
- **Hinglish (9/10):** Kaun internet par sabse embarrassing cheezein search karega jab unhe lagega koi nahi dekh raha?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 7, 'game_compatibility': 8, 'age_suitability': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['awkward for wrong reasons', 'too invasive for a party game']`

### #271 — `gemv2_core_20k_friendship_test_normal_a62b4a8fae` [Overall 7.47/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `friendship_test` (`preference`) | `normal` | Mood: `funny` (['funny', 'competitive']) | Concept: `friendship_test` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Which celebrity would be the biggest fan of {player_name}'s imaginary bad band?
- **HI (8/10):** {player_name} के काल्पनिक बुरे बैंड का सबसे बड़ा फैन कौन सा मशहूर सितारा होगा?
- **Hinglish (9/10):** {player_name} ke imaginary bad band ka sabse bada fan kaunsa celebrity hoga?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 7, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['too specific/niche', 'sounds_ai_generated']`

### #272 — `gemv2_core_20k_hot_seat_teen_e8b4983b2e` [Overall 7.47/10 | Min 6.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (core) | `hot_seat` (`hot_seat`) | `teen` | Mood: `deep` (['deep', 'awkward']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (10/10):** Share a social crime you commit regularly that would make a perfectionist lose their mind.
- **HI (8/10):** ऐसी कोई सामाजिक गलती बताएं जो आप अक्सर करते हैं और जिससे कोई भी परफेक्शनिस्ट पागल हो सकता है।
- **Hinglish (10/10):** Koi aisa social crime share karo jo tum regular karte ho aur jisse koi perfectionist bilkul pagal ho jaye.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 7, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #273 — `gemv2_core_20k_finish_the_sentence_teen_1151bcd812` [Overall 7.47/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** I’ve always pretended to know how to fix a broken computer, but in reality, I...
- **HI (9/10):** मैंने हमेशा दिखावा किया है कि मुझे कंप्यूटर ठीक करना आता है, पर असल में मुझे...
- **Hinglish (10/10):** Maine hamesha dikhawa kiya hai ki mujhe computer theek karna aata hai, par asal mein mujhe...
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 7, 'game_compatibility': 8, 'relationship_relevance': 7, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 7, 'replayability': 6, 'intensity_accuracy': 7}` | **Adv Flags:** `['Boring topic', 'Feels like a generic icebreaker question rather than a party prompt']`

### #274 — `gemv2_core_20k_rapid_fire_adult_e49d27f389` [Overall 7.47/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `chaotic` (['chaotic', 'mysterious']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Everyone has a secret role. If someone guesses your secret identity correctly, you must swap roles immediately!
- **HI (9/10):** सबके पास एक सीक्रेट रोल है। अगर कोई तुम्हारी पहचान सही गेस कर ले, तो तुम्हें तुरंत रोल बदलना होगा!
- **Hinglish (10/10):** Sabke paas ek secret role hai. Agar koi tumhari pehchan sahi guess kar le, toh tumhe turant role badalna hoga!
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 7, 'game_compatibility': 7, 'relationship_relevance': 7, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Vague rules', 'Lacks a clear hook for the players to actually do something']`

### #275 — `gemv2_core_20k_never_have_i_ever_adult_1238c9a477` [Overall 7.4/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `romantic` (['romantic', 'awkward']) | Concept: `real_life_social_situations` | Target: `SUBGROUP` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever thought a first date activity was way too intense, but I was too polite to say anything.
- **HI (7/10):** मुझे कभी किसी पहली डेट की एक्टिविटी बहुत भारी लगी हो, लेकिन मैंने शराफत में कुछ नहीं कहा।
- **Hinglish (9/10):** Mujhe kabhi koi first date activity bahut intense lagi ho, lekin maine sharam ke maare kuch nahi bola.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 7, 'replayability': 7, 'localization_quality': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too wordy', 'Lacks punch']`

### #276 — `gemv2_core_20k_rapid_fire_adult_a5209794ec` [Overall 7.4/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `competitive` (['competitive', 'chaotic']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (10/10):** Build a story one sentence at a time, but avoid the forbidden word! Stumble and you face a penalty.
- **HI (7/10):** एक-एक वाक्य करके कहानी बनाओ, लेकिन वर्जित शब्द का इस्तेमाल मत करना! अटक गए तो तुम्हें पेनल्टी झेलनी पड़ेगी।
- **Hinglish (6/10):** Ek-ek vakya karke kahani banao, lekin varjit shabd ka istemaal mat karna! Atak gaye toh tumhe penalty jhelni padegi.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 7, 'game_compatibility': 8, 'relationship_relevance': 7, 'cultural_relevance': 8, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 6, 'intensity_accuracy': 7}` | **Adv Flags:** `["Classic 'Taboo' clone", 'Boring and overdone']`

### #277 — `gemv2_adult_relationship_5k_rapid_fire_adult_46c250fb97` [Overall 7.4/10 | Min 7.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `competitive` (['competitive', 'spicy']) | Concept: `bluffing` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Pass a mundane object to someone, lying about it being something 'forbidden' or 'dangerous'. The person who catches your lie gets to demand a spicy truth about your most recent dating disaster.
- **HI (8/10):** Kisi ko ek sadharan si cheez pakdao aur jhooth bolo ki woh kuch 'forbidden' ya 'khatarnak' hai. Jo aapka jhooth pakdega, woh aapki recent dating disaster ke baare mein ek spicy sach pooch sakta hai.
- **Hinglish (9/10):** Kisi ko ek sadharan si cheez pakdao aur jhooth bolo ki woh kuch 'forbidden' ya 'khatarnak' hai. Jo aapka jhooth pakdega, woh aapki recent dating disaster ke baare mein ek spicy sach pooch sakta hai.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 7, 'game_compatibility': 8, 'age_suitability': 8, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 7, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #278 — `gemv2_core_20k_wrong_answers_only_teen_74cd3f6011` [Overall 7.33/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `wrong_answers_only` (`wrong_answer`) | `teen` | Mood: `savage` (['savage', 'chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Wrong answers only: Who in this room would survive a mall zombie apocalypse the longest, and what one useless item from their pocket is their ultimate 'legendary' weapon?
- **HI (8/10):** Sirf galat jawab den: Is kamre mein kaun mall zombie apocalypse mein sabse lambe time tak tikega, aur unki pocket mein mili kaunsi useless cheez unka 'legendary' hathiyar hogi?
- **Hinglish (9/10):** Sirf galat jawab den: Is room mein kaun mall zombie apocalypse mein sabse zyada survive karega, aur unki pocket mein mili kaunsi faltu cheez unka 'legendary' weapon hogi?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 7, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #279 — `gemv2_core_20k_rapid_fire_adult_15b756cd45` [Overall 7.33/10 | Min 6.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `competitive` (['competitive', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (10/10):** Who in the group would survive a zombie apocalypse based only on their outfit? The winner gets a 'useless sidekick'.
- **HI (8/10):** सिर्फ अपने कपड़ों को देखकर बताओ कि ग्रुप में कौन ज़ोंबी सर्वनाश से सबसे लंबे समय तक बचेगा? जीतने वाले को एक 'बेकार साथी' मिलेगा।
- **Hinglish (7/10):** Sirf apne kapdon ko dekhkar batao ki group mein kaun zombie apocalypse se sabse lambe samay tak bachega? Jeetne wale ko ek 'bekaar saathi' milega.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 7, 'game_compatibility': 8, 'relationship_relevance': 7, 'cultural_relevance': 8, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #280 — `gemv2_adult_relationship_5k_truth_or_dare_adult_025c19bb61` [Overall 7.33/10 | Min 6.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (romantic_dares_kissing) | `truth_or_dare` (`dare`) | `adult` | Mood: `romantic` (['romantic', 'icebreaker']) | Concept: `quick_thinking` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `light` | Revised: `1`
- **EN (9/10):** In 30 seconds, list three traits of the person to your left that make them 'dangerously charming'—no physical descriptions allowed. If you stutter, you lose.
- **HI (8/10):** 30 सेकंड में, अपने बाईं ओर बैठे व्यक्ति की तीन ऐसी बातें बताएं जो उन्हें 'डेंजरसली चार्मिंग' बनाती हैं—शारीरिक बनावट का जिक्र मना है। अगर आप हकलाए, तो आप हार गए।
- **Hinglish (9/10):** 30 seconds mein, apne left wale person ki teen aisi baatein batao jo unhe 'dangerously charming' banati hain—no physical descriptions. Agar tum haklaye, toh tum haar gaye.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 8, 'game_compatibility': 8, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #281 — `gemv2_adult_relationship_5k_truth_or_dare_adult_a8a81d2ccc` [Overall 7.33/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `adult_relationship_5k` (romantic_dares_kissing) | `truth_or_dare` (`dare`) | `adult` | Mood: `romantic` (['romantic', 'spicy']) | Concept: `creative_confessions` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Describe {partner_name}'s 'inner wild side' using three metaphors; they must choose which one to activate for the night.
- **HI (6/10):** {partner_name} के 'अंदरूनी जंगली पहलू' का तीन रूपकों का उपयोग करके वर्णन करें; उन्हें चुनना होगा कि रात के लिए कौन सा सक्रिय करें।
- **Hinglish (9/10):** {partner_name} ke 'inner wild side' ko teen metaphors use karke describe karo; unhe choose karna hoga ki wo raat ke liye kaunsa activate karna chahte hain.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 6, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 6, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #282 — `gemv2_adult_relationship_5k_rapid_fire_adult_8bbb2ac79d` [Overall 7.33/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (couple_vs_couple_competitions) | `rapid_fire` (`rapid`) | `adult` | Mood: `chaotic` (['chaotic', 'mysterious']) | Concept: `mystery_suspense` | Target: `SUBGROUP` | Intensity: `5` | Contact: `none` | Revised: `0`
- **EN (9/10):** The Saboteur must build a house of cards while being interrogated. If they succeed without getting caught, everyone must share a scandalous rumor.
- **HI (8/10):** Saboteur ko interrogation ke dauran cards ka ghar banana hai. Agar woh bina pakde safal ho gaye, toh baaki sabko ek scandalous rumor share karni hogi.
- **Hinglish (9/10):** Saboteur ko interrogation ke dauran cards ka ghar banana hai. Agar woh bina pakde safal ho gaye, toh baaki sabko ek scandalous rumor share karni hogi.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 8, 'game_compatibility': 7, 'age_suitability': 8, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 7, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'instruction_clarity': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `['Building a house of cards is too slow and tedious for a party', "The 'scandalous rumor' requirement is forced"]`

### #283 — `gemv2_core_20k_rapid_fire_adult_adf2b82faa` [Overall 7.2/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (dating_experiences) | `rapid_fire` (`rapid`) | `adult` | Mood: `chaotic` (['chaotic', 'funny']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `5` | Contact: `none` | Revised: `1`
- **EN (10/10):** {player_name} and {target_name}, negotiate who gets the last piece of pizza, but you must speak exclusively in high-pitched, dramatic operatic voices!
- **HI (9/10):** {player_name} और {target_name}, आखिरी पिज्जा स्लाइस के लिए नेगोशिएट करो, लेकिन तुम्हें सिर्फ ऊंची और ड्रामा वाली ओपेरा आवाज़ में ही बात करनी होगी!
- **Hinglish (10/10):** {player_name} aur {target_name}, aakhri pizza slice ke liye negotiate karo, lekin tumhe sirf oonchi aur drama wali opera aawaaz mein hi baat karni hogi!
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 7, 'game_compatibility': 8, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 6}` | **Adv Flags:** `None`

### #284 — `gemv2_core_20k_friendship_test_normal_1c44fdd3a5` [Overall 7.13/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `friendship_test` (`preference`) | `normal` | Mood: `wholesome` (['wholesome', 'chaotic']) | Concept: `friendship_test` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** How would {player_name} spend a 'useless' magical windfall of money?
- **HI (7/10):** {player_name} पैसों के एक ऐसे जादुई इनाम को कैसे खर्च करेंगे जिसका कोई प्रैक्टिकल उपयोग नहीं है?
- **Hinglish (9/10):** {player_name} paise ke us magical reward ko kaise spend karenge jiska koi practical use nahi hai?
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 7, 'game_compatibility': 7, 'relationship_relevance': 7, 'natural_wording': 7, 'cultural_relevance': 7, 'unpredictability': 7, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 7, 'instruction_clarity': 8, 'intensity_accuracy': 6}` | **Adv Flags:** `['boring', 'cliché']`

### #285 — `gemv2_core_20k_never_have_i_ever_teen_d9edc7a521` [Overall 7.13/10 | Min 6.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `never_have_i_ever` (`statement`) | `teen` | Mood: `reckless` (['reckless', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever committed a tiny crime; tell us about something minor you did today and let the group assign you a punishment.
- **HI (8/10):** मैंने कभी छोटा सा अपराध नहीं किया; बताओ आज तुमने क्या छोटी सी गलती की और ग्रुप को तुम्हें सज़ा तय करने दो।
- **Hinglish (9/10):** Never have I ever tiny crime nahi kiya; batao aaj tumne kya choti si galti ki aur group ko tumhare liye punishment decide karne do.
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 6, 'originality': 6, 'mood_accuracy': 7, 'game_compatibility': 7, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 6, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #286 — `gemv2_core_20k_five_second_rule_teen_3369fb0dba` [Overall 7.07/10 | Min 6.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `five_second_rule` (`five_second`) | `teen` | Mood: `competitive` (['competitive', 'funny']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Act out a disastrous first date experience, using a random household object as a prop every time.
- **HI (8/10):** अपनी पहली डेट के किसी खराब अनुभव को अभिनय करके दिखाएं, और हर बार किसी घरेलू सामान का प्रॉप की तरह इस्तेमाल करें।
- **Hinglish (10/10):** अपनी पहली डेट का कोई खराब एक्सपीरियंस एक्ट करके दिखाओ, और हर बार किसी घर की चीज़ को प्रॉप की तरह यूज़ करो।
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 6, 'mood_accuracy': 7, 'game_compatibility': 6, 'age_suitability': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 6, 'social_interaction_potential': 8, 'replayability': 6, 'localization_quality': 8, 'instruction_clarity': 7, 'intensity_accuracy': 6}` | **Adv Flags:** `['impractical to find random objects in 5 seconds', 'too much setup for a short game']`

### #287 — `gemv2_core_20k_never_have_i_ever_adult_7d3860d8ef` [Overall 7.07/10 | Min 5.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (romantic_flirting) | `never_have_i_ever` (`statement`) | `adult` | Mood: `spicy` (['spicy', 'awkward']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever had a secret wish that I was too embarrassed to tell anyone until now.
- **HI (7/10):** मैंने कभी कोई ऐसा गुप्त सपना नहीं देखा जो बताने में मुझे शर्म आती हो।
- **Hinglish (9/10):** Never have I ever koi aisa secret wish rakha ho jo share karne mein sharam aati ho.
- **Dimensions <9:** `{'entertainment_value': 6, 'creativity': 5, 'originality': 5, 'mood_accuracy': 7, 'game_compatibility': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 5, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 7, 'intensity_accuracy': 7}` | **Adv Flags:** `['Too vague', 'Lacks specific hook', 'Boring prompt']`

### #288 — `gemv2_core_20k_finish_the_sentence_teen_8ebbe486e9` [Overall 7.0/10 | Min 5.0/10 | Adv: `revise` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `chaotic` (['chaotic', 'nostalgic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (10/10):** The most unhinged thing I did at my high school graduation party was...
- **HI (9/10):** मेरे हाई स्कूल ग्रेजुएशन पार्टी में मैंने जो सबसे पागलपन वाली हरकत की थी, वह थी...
- **Hinglish (10/10):** Mere high school graduation party mein maine jo sabse pagalpan wali harkat ki thi, woh thi...
- **Dimensions <9:** `{'entertainment_value': 6, 'creativity': 5, 'originality': 5, 'mood_accuracy': 7, 'game_compatibility': 8, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 5, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 7}` | **Adv Flags:** `None`

### #289 — `gemv2_adult_relationship_5k_most_likely_to_adult_bb71bc101a` [Overall 7.0/10 | Min 5.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `competitive` (['competitive', 'funny']) | Concept: `predictions` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who is most likely to accurately predict exactly how {partner_name} would react if a waiter brought them the wrong order at a five-star restaurant?
- **HI (7/10):** कौन सबसे सटीक भविष्यवाणी कर सकता है कि अगर पांच-सितारा होटल में वेटर गलत ऑर्डर लाए, तो {partner_name} का रिएक्शन क्या होगा?
- **Hinglish (7/10):** Kaun sabse sateek bhavishyawani kar sakta hai ki agar five-star hotel mein waiter galat order laye, toh {partner_name} ka reaction kya hoga?
- **Dimensions <9:** `{'entertainment_value': 6, 'creativity': 6, 'originality': 6, 'mood_accuracy': 6, 'game_compatibility': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 5, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 7, 'intensity_accuracy': 6}` | **Adv Flags:** `None`

### #290 — `gemv2_adult_relationship_5k_would_you_rather_adult_f85be2e6de` [Overall 7.0/10 | Min 5.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (bold_relationship_questions) | `would_you_rather` (`dilemma`) | `adult` | Mood: `wholesome` (['wholesome', 'icebreaker']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Would you rather have a partner who is a complete morning person or a complete night owl like you?
- **HI (8/10):** क्या आप ऐसा पार्टनर चाहेंगे जो सुबह जल्दी उठने वाला हो या आपकी तरह देर रात तक जागने वाला?
- **Hinglish (9/10):** Would you rather aisa partner chahenge jo morning person ho ya aapki tarah late night owl?
- **Dimensions <9:** `{'entertainment_value': 6, 'creativity': 5, 'originality': 5, 'mood_accuracy': 7, 'game_compatibility': 7, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 5, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 6}` | **Adv Flags:** `['boring', 'predictable']`

### #291 — `gemv2_adult_relationship_5k_would_you_rather_adult_0819f0e8fb` [Overall 7.0/10 | Min 5.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (bold_relationship_questions) | `would_you_rather` (`dilemma`) | `adult` | Mood: `wholesome` (['wholesome', 'romantic']) | Concept: `real_life_social_situations` | Target: `PAIR` | Intensity: `2` | Contact: `light` | Revised: `0`
- **EN (9/10):** Would you rather always hold hands in public or always be sitting next to each other on the couch?
- **HI (8/10):** क्या आप पब्लिक में हमेशा हाथ पकड़ना चाहेंगे या सोफे पर हमेशा एक-दूसरे के पास बैठना चाहेंगे?
- **Hinglish (9/10):** Would you rather public mein hamesha haath pakadna chahenge ya couch par hamesha ek-doosre ke saath baithna?
- **Dimensions <9:** `{'entertainment_value': 6, 'creativity': 5, 'originality': 5, 'mood_accuracy': 7, 'game_compatibility': 7, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 8, 'unpredictability': 5, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 8, 'intensity_accuracy': 6}` | **Adv Flags:** `['boring', 'low stakes']`

### #292 — `gemv2_core_20k_five_second_rule_teen_a18247ce96` [Overall 6.93/10 | Min 5.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `five_second_rule` (`five_second`) | `teen` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `4` | Contact: `none` | Revised: `0`
- **EN (9/10):** Perform a dramatic monologue as a sentient kitchen appliance that has seen too much at a party.
- **HI (7/10):** एक ऐसे किचन अप्लायंस की तरह ड्रामा करें जिसे पार्टी में बहुत कुछ ऐसा देख लिया है जो उसे नहीं देखना चाहिए था।
- **Hinglish (9/10):** एक ऐसे किचन अप्लायंस की तरह एक्टिंग करो जो पार्टी में बहुत कुछ देख चुका है, हर 5 सेकंड में अपना एक्सेंट बदलो।
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 8, 'originality': 8, 'mood_accuracy': 7, 'game_compatibility': 5, 'age_suitability': 8, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 7, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 7, 'instruction_clarity': 6, 'intensity_accuracy': 6}` | **Adv Flags:** `['too long for a 5-second rule game', 'cringe-inducing performance requirement']`

### #293 — `gemv2_core_20k_friendship_test_normal_4bc8072de2` [Overall 6.8/10 | Min 5.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `friendship_test` (`preference`) | `normal` | Mood: `wholesome` (['wholesome', 'chaotic']) | Concept: `friendship_test` | Target: `ALL_PLAYERS` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** If {player_name} had to live with one mundane object on a deserted island, what would it be?
- **HI (9/10):** अगर {player_name} को एक सुनसान द्वीप पर किसी एक साधारण चीज़ के साथ रहना पड़े, तो वह क्या होगी?
- **Hinglish (9/10):** Agar {player_name} ko ek sunsaan island par kisi ek boring cheez ke saath rehna pade, toh woh kya hogi?
- **Dimensions <9:** `{'entertainment_value': 6, 'creativity': 5, 'originality': 5, 'mood_accuracy': 8, 'game_compatibility': 7, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 5, 'social_interaction_potential': 6, 'replayability': 5, 'localization_quality': 8, 'intensity_accuracy': 6}` | **Adv Flags:** `['cliché', 'boring', 'sounds_ai_generated']`

### #294 — `gemv2_adult_relationship_5k_truth_or_dare_adult_7bb8715732` [Overall 6.8/10 | Min 5.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (romantic_dares_kissing) | `truth_or_dare` (`dare`) | `adult` | Mood: `romantic` (['romantic', 'competitive']) | Concept: `playful_debates` | Target: `COUPLE_VS_COUPLE` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Debate if a deserted beach or a high-rise city storm is better for a romantic escape. Partners must defend their least favorite.
- **HI (7/10):** बहस करें कि रोमांटिक एस्केप के लिए सुनसान बीच बेहतर है या शहर की बारिश। जोड़ियों को अपने सबसे कम पसंदीदा विकल्प का समर्थन करना होगा।
- **Hinglish (9/10):** debate karo ki deserted beach ya high-rise city storm romantic escape ke liye better hai. Partners ko apne least favorite setting ko defend karna hoga.
- **Dimensions <9:** `{'entertainment_value': 6, 'creativity': 6, 'originality': 6, 'mood_accuracy': 7, 'game_compatibility': 7, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 5, 'social_interaction_potential': 7, 'replayability': 5, 'localization_quality': 7, 'instruction_clarity': 8, 'intensity_accuracy': 6}` | **Adv Flags:** `["Boring, debate-club style prompt that kills the 'spicy' mood."]`

### #295 — `gemv2_core_20k_five_second_rule_teen_1a5c2e9f59` [Overall 6.73/10 | Min 5.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `five_second_rule` (`five_second`) | `teen` | Mood: `funny` (['funny', 'chaotic']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Explain how you accidentally started a local rumor that you are a minor celebrity in a different country.
- **HI (8/10):** बताएं कि कैसे आपने गलती से यह अफवाह फैला दी कि आप किसी दूसरे देश में छोटे-मोटे सेलिब्रिटी हैं।
- **Hinglish (9/10):** ये बताओ कि कैसे आपने गलती से ये अफवाह उड़ा दी कि आप किसी दूसरे देश में एक सेलिब्रिटी हो, कहानी में एक नकली फल का ज़िक्र करो।
- **Dimensions <9:** `{'entertainment_value': 7, 'creativity': 7, 'originality': 7, 'mood_accuracy': 7, 'game_compatibility': 5, 'age_suitability': 8, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 6, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 8, 'instruction_clarity': 6, 'intensity_accuracy': 5}` | **Adv Flags:** `['too complex for a 5-second limit', 'requires too much improv storytelling']`

### #296 — `gemv2_adult_relationship_5k_truth_or_dare_adult_75e5981a12` [Overall 6.6/10 | Min 5.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (romantic_dares_kissing) | `truth_or_dare` (`dare`) | `adult` | Mood: `romantic` (['romantic', 'deep']) | Concept: `predictions` | Target: `PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Predict where {partner_name} will want to be in five years regarding adventure, and ask them if they want to spice up their path.
- **HI (7/10):** अनुमान लगाएं कि {partner_name} पांच साल बाद एडवेंचर के मामले में कहां होंगे, और उनसे पूछें कि क्या वो इसे और मसालेदार बनाना चाहते हैं।
- **Hinglish (9/10):** predict karo ki {partner_name} five years mein adventure ke mamle mein kahan honge, aur unse pucho ki kya wo apne path ko spice up karna chahte hain.
- **Dimensions <9:** `{'entertainment_value': 6, 'creativity': 5, 'originality': 5, 'mood_accuracy': 7, 'game_compatibility': 7, 'relationship_relevance': 8, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 5, 'social_interaction_potential': 6, 'replayability': 5, 'localization_quality': 7, 'instruction_clarity': 8, 'intensity_accuracy': 6}` | **Adv Flags:** `["Too heavy and serious for a party game; 'spice up their path' sounds like corporate jargon."]`

### #297 — `gemv2_adult_relationship_5k_would_you_rather_adult_fac84c673b` [Overall 6.53/10 | Min 5.0/10 | Adv: `accept` | `rejected`]
- **Meta:** `adult_relationship_5k` (bold_relationship_questions) | `would_you_rather` (`dilemma`) | `adult` | Mood: `chaotic` (['chaotic', 'competitive']) | Concept: `real_life_social_situations` | Target: `COUPLE_VS_COUPLE` | Intensity: `2` | Contact: `none` | Revised: `0`
- **EN (9/10):** Would you rather spend a weekend with another couple and never leave the room or spend it alone in a house with no internet?
- **HI (8/10):** क्या आप किसी दूसरे कपल के साथ एक वीकेंड बिताना चाहेंगे और कमरे से बाहर न निकलें या बिना इंटरनेट के किसी घर में अकेले?
- **Hinglish (9/10):** Would you rather kisi doosre couple ke saath weekend bitana chahenge ya bina internet ke kisi ghar mein akele?
- **Dimensions <9:** `{'entertainment_value': 6, 'creativity': 5, 'originality': 5, 'mood_accuracy': 6, 'game_compatibility': 7, 'relationship_relevance': 7, 'natural_wording': 7, 'cultural_relevance': 7, 'unpredictability': 5, 'social_interaction_potential': 7, 'replayability': 6, 'localization_quality': 7, 'instruction_clarity': 8, 'intensity_accuracy': 6}` | **Adv Flags:** `None`

### #298 — `gemv2_core_20k_never_have_i_ever_teen_a1bd05094b` [Overall 6.47/10 | Min 5.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `never_have_i_ever` (`statement`) | `teen` | Mood: `awkward` (['awkward', 'funny']) | Concept: `real_life_social_situations` | Target: `ALL_PLAYERS` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Never have I ever been the subject of a cringeworthy party moment; write a diary entry about a weird thing you saw today without using names.
- **HI (7/10):** मैंने कभी पार्टी में कोई अजीब हरकत नहीं की; एक डायरी एंट्री लिखो आज की किसी अजीब घटना के बारे में बिना नाम लिए।
- **Hinglish (9/10):** Never have I ever koi cringe party moment experience nahi kiya; aaj ki koi ajeeb si party incident ke baare mein bina naam liye diary entry likho.
- **Dimensions <9:** `{'entertainment_value': 6, 'creativity': 5, 'originality': 5, 'mood_accuracy': 7, 'game_compatibility': 6, 'relationship_relevance': 8, 'natural_wording': 7, 'cultural_relevance': 7, 'unpredictability': 5, 'social_interaction_potential': 6, 'replayability': 5, 'localization_quality': 7, 'instruction_clarity': 8, 'intensity_accuracy': 6}` | **Adv Flags:** `['Writing a diary entry is a solitary, boring activity that kills the party momentum.', 'Too introspective for a group game.']`

### #299 — `gemv2_core_20k_finish_the_sentence_teen_198d037571` [Overall 6.4/10 | Min 5.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `finish_the_sentence` (`sentence`) | `teen` | Mood: `savage` (['savage', 'funny']) | Concept: `real_life_social_situations` | Target: `INDIVIDUAL` | Intensity: `3` | Contact: `none` | Revised: `1`
- **EN (9/10):** The most ridiculous reason {player_name} would get kicked out of a funeral is because they...
- **HI (7/10):** किसी के अंतिम संस्कार से {player_name} के बाहर निकाले जाने की सबसे फनी वजह होगी कि वे...
- **Hinglish (6/10):** Kisi ke antim sanskar se {player_name} ke bahar nikale jaane ki sabse funny wajah hogi ki ve...
- **Dimensions <9:** `{'entertainment_value': 6, 'creativity': 5, 'originality': 5, 'mood_accuracy': 7, 'game_compatibility': 7, 'age_suitability': 6, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 6, 'unpredictability': 6, 'social_interaction_potential': 7, 'replayability': 5, 'localization_quality': 6, 'intensity_accuracy': 6}` | **Adv Flags:** `['edgy for the sake of being edgy', 'cliché funeral joke trope', 'potentially offensive without being funny']`

### #300 — `gemv2_core_20k_five_second_rule_teen_b18a3209f7` [Overall 6.27/10 | Min 5.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `core_20k` (core) | `five_second_rule` (`five_second`) | `teen` | Mood: `mysterious` (['mysterious', 'competitive']) | Concept: `real_life_social_situations` | Target: `MULTI_PAIR` | Intensity: `3` | Contact: `none` | Revised: `0`
- **EN (9/10):** Identify the 'secret agenda' of the party by asking questions about everyone's drink.
- **HI (6/10):** सबके ड्रिंक के बारे में सवाल पूछकर पार्टी के पीछे के 'गुप्त एजेंडे' को पहचानने की कोशिश करें।
- **Hinglish (9/10):** सबके ड्रिंक को लेकर सवाल पूछकर पार्टी का 'सीक्रेट एजेंडा' गेस करो, जैसे कि सबको उल्टा चलना है।
- **Dimensions <9:** `{'entertainment_value': 6, 'creativity': 6, 'originality': 6, 'mood_accuracy': 7, 'game_compatibility': 5, 'age_suitability': 8, 'relationship_relevance': 7, 'natural_wording': 8, 'cultural_relevance': 7, 'unpredictability': 6, 'social_interaction_potential': 6, 'replayability': 5, 'localization_quality': 6, 'instruction_clarity': 6, 'intensity_accuracy': 5}` | **Adv Flags:** `['too abstract', 'confusing instructions for a fast-paced game']`

### #301 — `gemv2_adult_relationship_5k_most_likely_to_adult_b43f9312ea` [Overall 5.8/10 | Min 3.0/10 | Adv: `discard` | `rejected`]
- **Meta:** `adult_relationship_5k` (multi_couple_challenges) | `most_likely_to` (`nomination`) | `adult` | Mood: `chaotic` (['savage', 'chaotic']) | Concept: `playful_debates` | Target: `ALL_PLAYERS` | Intensity: `5` | Contact: `none` | Revised: `1`
- **EN (9/10):** Who is most likely to start an absolute war at the dinner table over whether pineapple actually belongs on pizza or if it's a culinary crime?
- **HI (7/10):** कौन पिज्जा पर अनानास (pineapple) को लेकर डिनर टेबल पर जंग छेड़ देगा और उसे एक 'पाक अपराध' (culinary crime) साबित करेगा?
- **Hinglish (9/10):** Kaun pizza par pineapple ko lekar dinner table par jung chhed dega aur ise ek 'culinary crime' sabit karega?
- **Dimensions <9:** `{'entertainment_value': 5, 'creativity': 4, 'originality': 3, 'mood_accuracy': 5, 'game_compatibility': 7, 'relationship_relevance': 7, 'natural_wording': 7, 'cultural_relevance': 6, 'unpredictability': 3, 'social_interaction_potential': 6, 'replayability': 4, 'localization_quality': 7, 'intensity_accuracy': 5}` | **Adv Flags:** `['The pineapple on pizza debate is the most tired, cliché internet trope in existence.', "It is not a 'savage' or 'chaotic' question; it is a boring conversation starter."]`
