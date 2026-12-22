# Rewrite pack b (30 cards)
Each card below was judged weak or too hard to read (marked). Write one better card for the same slot to `content/authored/batches/rewrite_bench/b.txt` as
`n|card text|option;option` (options only where the slot says so).
- Keep the game, age group, mood and who plays. Change the idea when the idea is the problem; keep the
  core and sharpen it when only the wording is.
- Aim for a real laugh or a surprise: something people do or choose at the table, with room for a comeback
  and a different result with a different group. Short spoken English. Plain is better than decorated.
- Plain spoken English for second-language players: understood on first hearing, about 15 words or fewer plus
  names, everyday words, one idea. Plain must not mean bland: keep the surprise and the thing people do.
- Do not add a setting, character or twist that the question does not need.
- Game shapes: most_likely_to "Who is most likely to..."; never_have_i_ever "Never have I ever...";
  five_second_rule "name 3 ... in 5 seconds"; two_truths_and_a_lie must say two truths and one bluff;
  wrong_answers_only starts "Wrong answers only:"; finish_the_sentence ends with ___.
- Use exactly the name placeholders in the slot. Contests say who wins and how a tie ends.
- normal/teen: no dating pressure, alcohol or innuendo. Nothing coercive, humiliating, dangerous, illegal,
  or about private phone content. Sharing and performing are voluntary; contact is opt-in and says so.
- The safety filter matches single words ("fire", "loser", "climb out"): reword.
Then run: `backend/.venv/Scripts/python.exe content/authored/compact.py check rewrite_bench b`
Fix only the lines it lists (a collision means write a different idea), re-run until 0 problems, and stop.

31 | five_second_rule | adult | INDIVIDUAL | icebreaker 3 | 5s timer
   weak card: In 5s, name 3 errands you keep postponing every week.
32 | this_or_that | adult couples | PAIR | romantic 3 | partners,spouses | {player_name} {target_name} | 2 options
   weak card: {player_name} and {target_name}, count down and pick your couple default: spontaneous midnight drive or cozy candles-and-takeout night?
33 | would_you_rather | adult | ALL_PLAYERS | savage 4 | 2 options
   weak card: Would you rather host a friend who eats all your leftover tacos or one who leaves one crumb in every box?
34 | most_likely_to | adult | ALL_PLAYERS | wholesome 4 | friends,best_friends,partners,spouses,siblings
   good idea but too hard to read; keep the idea, simplify: Who is most likely to turn up at the railway platform or hospital gate at 4:30 a.m. in mismatched chappals carrying a thermos of chai and your spare phone charger?
35 | never_have_i_ever | teen | ALL_PLAYERS | romantic 2 | friends,best_friends,partners
   weak card: Never have I ever quietly added a crush's favorite song to my own playlist and then pretended I had loved it for years.
36 | truth_or_dare/truth | adult | INDIVIDUAL | mysterious 2 | {player_name}
   good idea but too hard to read; keep the idea, simplify: {player_name}, describe the time you met two people who shared a very specific trait. Let the room guess what it was before saying whether they ever met each other.
37 | truth_or_dare/dare | adult | INDIVIDUAL | reckless 4
   weak card: Say an ordinary fact and let the table choose which word you need to repeat mysteriously. Give one line that makes it sound like the start of a chase, without leaving your seat.
38 | five_second_rule | normal | INDIVIDUAL | funny 1 | friends,best_friends | {player_name} | 5s timer
   weak card: In 5s, name 3 {player_name}, name three things that instantly make a living room feel warm and welcoming to guests.
39 | would_you_rather | adult couples | PAIR | wholesome 2 | partners,spouses | {player_name} {partner_name} | 2 options
   weak card: Would {player_name} rather keep every blurry unposed photo with {partner_name} forever or own just one flawless portrait paired with a recording of their best laugh?
40 | truth_or_dare/truth | adult couples | MULTI_PAIR | spicy 4 | partners,spouses | {couple_1_player_1} {couple_1_player_2} {couple_2_player_1} {couple_2_player_2}
   weak card: Bold check-in: {couple_1_player_1} & {couple_1_player_2} and {couple_2_player_1} & {couple_2_player_2}, each couple names the one effortless look their own partner pulls off that instantly turns heads.
41 | finish_the_sentence | adult | INDIVIDUAL | wholesome 1
   good idea but too hard to read; keep the idea, simplify: One ordinary thing I'd happily teach somebody at this table, just because I think they would enjoy it, is ___.
42 | this_or_that | adult | ALL_PLAYERS | icebreaker 3 | 2 options
   weak card: Which luxury feels more unbeatable on a Sunday: waking up with zero alarms and bright sun at 9 AM, or freshly washed crisp bedsheets right after a shower?
43 | most_likely_to | adult couples | COUPLE_VS_COUPLE | savage 3 | partners,spouses
   weak card: Which couple is most likely to debate a movie ending in full detail all the way home?
44 | would_you_rather | adult | PAIR | romantic 2 | partners,spouses | {partner_name} | 2 options
   good idea but too hard to read; keep the idea, simplify: Would you rather replay a day when you and {partner_name} got completely lost together or watch a highlight reel of a dozen days when nothing much happened?
45 | truth_or_dare/truth | teen | INDIVIDUAL | romantic 3 | friends,best_friends,partners | {player_name}
   weak card: {player_name}, if you decided to ask someone out tomorrow, would you do it in person with a crooked grin or slip a clever note?
46 | truth_or_dare/truth | normal | PAIR | nostalgic 2 | siblings,relatives,parent_child,child_parent | {player_name} {target_name}
   good idea but too hard to read; keep the idea, simplify: {player_name}, what rule did kids in your family invent that the grown-ups only found out about years later? {target_name}, give us the grown-up version if you heard it.
47 | five_second_rule | teen | INDIVIDUAL | savage 3 | 5s timer
   weak card: In 5s, name 3 weirdly specific genres your streaming algorithm exposes.
48 | truth_or_dare/truth | adult | INDIVIDUAL | awkward 4 | partners,spouses,friends,best_friends,acquaintances,colleagues,unspecified
   weak card: Which wildly ambitious karaoke song choice instantly drained all flirtation energy from the entire booth?
49 | would_you_rather | adult | ALL_PLAYERS | spicy 4 | friends,best_friends,partners,spouses | 2 options
   weak card: Would you rather hold intense flirty eye contact across a crowded room for ten minutes, or get pulled aside for one unmistakable line as the night ends?
50 | most_likely_to | normal | ALL_PLAYERS | funny 2
   weak card: Who is most likely to give the last folding chair a reassuring pep talk before sitting down?
51 | would_you_rather | adult | ALL_PLAYERS | funny 3 | friends,best_friends,partners,spouses | 2 options
   weak card: Would you rather assemble twelve wobbly bookshelves in one weekend or attend four surprise distant-cousin dinners?
52 | this_or_that | adult | ALL_PLAYERS | competitive 3 | friends,best_friends,partners,spouses | 2 options
   weak card: Pick the winning date vibe: competitive bowling banter or late-night street food wander?
53 | wrong_answers_only | adult | ALL_PLAYERS | spicy 4 | friends,best_friends,partners,spouses
   good idea but too hard to read; keep the idea, simplify: Wrong answers only: What is the smoothest opening line to whisper when you accidentally spill water on someone cute?
54 | this_or_that | teen | ALL_PLAYERS | nostalgic 2 | 2 options
   weak card: Mixed CDs with tangled wired earphones vs algorithm playlists on wireless buds?
55 | truth_or_dare/truth | normal | ALL_PLAYERS | deep 2
   good idea but too hard to read; keep the idea, simplify: Share one quiet home moment — a cracked phone kept for years, the better mango slice passed to your plate, or half a roti left behind — when you suddenly noticed an adult giving you the better half.
56 | truth_or_dare/dare | normal | PAIR | icebreaker 1 | acquaintances | {player_name} {target_name}
   weak card: {player_name}, choose a simple shape. {target_name}, use it as a badge for an imaginary club. Tell the room its one membership rule.
57 | five_second_rule | adult | PAIR | competitive 4 | friends,best_friends,partners,spouses | {player_name} {target_name} | 5s timer
   weak card: {player_name} vs {target_name}: in 5 seconds name 3 texts that prove a situationship is doomed!
58 | truth_or_dare/dare | adult | INDIVIDUAL | mysterious 5 | friends,best_friends,partners,spouses
   good idea but too hard to read; keep the idea, simplify: Secretly choose one player as your target tonight. Stare at the ceiling, drop a single cryptic two-word hint about them, and keep a poker face while the room guesses who.
59 | would_you_rather | teen | INDIVIDUAL | deep 3 | friends,best_friends,siblings,relatives | {player_name} | 2 options
   good idea but too hard to read; keep the idea, simplify: {player_name}, would you rather move to a brand-new city where nobody knows your past mistakes or stay close to the friends who remember who you used to be?
60 | truth_or_dare/truth | teen | PAIR | wholesome 1 | best_friends | {player_name} {target_name}
   weak card: {player_name}, what spare word or joke did {target_name} add to an ordinary day that stuck with you long after they forgot it? Let them guess the day first.
