# Rewrite pack c (30 cards)
Each card below was judged weak or too hard to read (marked). Write one better card for the same slot to `content/authored/batches/rewrite_bench/c.txt` as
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
Then run: `backend/.venv/Scripts/python.exe content/authored/compact.py check rewrite_bench c`
Fix only the lines it lists (a collision means write a different idea), re-run until 0 problems, and stop.

61 | truth_or_dare/dare | adult couples | PAIR | chaotic 4 | partners,spouses | {player_name} {target_name}
   good idea but too hard to read; keep the idea, simplify: {player_name} and {target_name}, voice a dramatic 20-second movie trailer turning your last busy weekday into a wild undercover chase.
62 | rapid_fire | normal | PAIR | competitive 2 | {player_name} {target_name} | 20s timer
   good idea but too hard to read; keep the idea, simplify: 20-second snack volley between {player_name} and {target_name}! Take turns naming street foods with zero repeats. Repeating a dish or pausing over 3 seconds loses immediately; if both keep going at 20 seconds, whoever answered last wins.
63 | never_have_i_ever | teen | ALL_PLAYERS | reckless 2
   good idea but too hard to read; keep the idea, simplify: Never have I ever slammed my phone face down right after sending a risky joke and waited five agonizing minutes to look back.
64 | wrong_answers_only | teen | ALL_PLAYERS | awkward 2
   weak card: Wrong answers only: why do wireless earbuds always wait for the quietest hallway to loudly announce disconnected?
65 | truth_or_dare/dare | adult couples | MULTI_PAIR | chaotic 2 | partners,spouses | {couple_1_player_1} {couple_1_player_2} {couple_2_player_1} {couple_2_player_2}
   good idea but too hard to read; keep the idea, simplify: {couple_1_player_1} and {couple_1_player_2}, brainstorm one frightening-sounding daily special from your household. {couple_2_player_1} and {couple_2_player_2}, do the voice of the person who orders one without asking what it is. Then swap jobs.
66 | never_have_i_ever | adult | ALL_PLAYERS | nostalgic 4
   weak card: Never have I ever driven past a favorite old cafe or hangout spot and felt a sudden wave of time moving too fast.
67 | most_likely_to | adult couples | MULTI_PAIR | spicy 4 | partners,spouses | {couple_1_player_1} {couple_1_player_2} {couple_2_player_1} {couple_2_player_2}
   good idea but too hard to read; keep the idea, simplify: Which couple is most likely to send shamelessly flirty texts to their own partner under the dinner table: {couple_1_player_1} with {couple_1_player_2}, or {couple_2_player_1} with {couple_2_player_2}?
68 | hot_seat | adult | INDIVIDUAL | deep 4 | {player_name}
   weak card: {player_name}, what was the first major invitation or expectation you turned down without inventing an elaborate excuse?
69 | two_truths_and_a_lie | teen | INDIVIDUAL | icebreaker 2 | friends,best_friends,siblings,relatives | {player_name}
   weak card: Theme: Clever exam-week shortcuts or study rituals you actually tried. {player_name}, give two truths and one believable lie.
70 | never_have_i_ever | adult couples | SUBGROUP | awkward 2 | friends,best_friends,partners,spouses | {selected_subgroup}
   weak card: Never have I ever sat awkwardly right beside {selected_subgroup} while they seriously debated an absurd relationship hypothetical.
71 | truth_or_dare/truth | adult couples | PAIR | spicy 4 | partners,spouses | {player_name} {partner_name}
   good idea but too hard to read; keep the idea, simplify: {player_name}, what exact sentence could {partner_name} drop in a low voice across a dinner table that would make you forget whatever you were about to order?
72 | this_or_that | adult couples | PAIR | spicy 4 | partners,spouses | {player_name} {partner_name} | 2 options
   weak card: {player_name} and {partner_name}, pick tonight's secret energy: teasing each other mercilessly over dessert or sneaking into soft music and low lights?
73 | most_likely_to | normal | ALL_PLAYERS | savage 2
   weak card: Who is most likely to divide the last bite into pieces so small no one gets to say it is finished? The winner explains how many pieces the system can handle.
74 | wrong_answers_only | teen | ALL_PLAYERS | reckless 3
   good idea but too hard to read; keep the idea, simplify: Wrong answers only: how do you smoothly walk past the front desk of a fancy hotel lobby when you clearly have zero reservation?
75 | hot_seat | adult | INDIVIDUAL | mysterious 4 | friends,best_friends,partners,spouses
   weak card: What personal comeback or quiet win do you almost never brag about aloud?
76 | most_likely_to | adult | ALL_PLAYERS | funny 3 | friends,best_friends,partners,spouses
   good idea but too hard to read; keep the idea, simplify: Who is most likely to walk into the supermarket for oat milk and leave with three artisan cheeses and a potted rosemary?
77 | never_have_i_ever | teen | ALL_PLAYERS | icebreaker 2 | friends,best_friends,siblings,relatives
   good idea but too hard to read; keep the idea, simplify: Never have I ever gotten into an unexpected 20-minute chat with a total stranger and still thought about their story weeks later.
78 | would_you_rather | adult | ALL_PLAYERS | deep 3 | 2 options
   good idea but too hard to read; keep the idea, simplify: Would you rather build deep roots in one neighborhood for twenty years or live in four completely different regions over the same stretch?
79 | truth_or_dare/dare | adult | INDIVIDUAL | mysterious 3
   good idea but too hard to read; keep the idea, simplify: Give the group an innocent reason someone might bring an empty suitcase to a party. Secretly pick one object in the room it was actually meant to fit and let them guess.
80 | most_likely_to | teen | ALL_PLAYERS | mysterious 2
   weak card: Who is most likely to convince the room they had nothing to do with a ridiculous mystery you invent on the spot?
81 | never_have_i_ever | teen | ALL_PLAYERS | icebreaker 2
   good idea but too hard to read; keep the idea, simplify: Never have I ever stashed so many extra ketchup sachets, hotel soaps, and wooden stir-sticks that one drawer turned into a mini museum.
82 | this_or_that | adult couples | PAIR | funny 2 | partners,spouses | {partner_name} {player_name} | 2 options
   weak card: Kitchen showdown with {partner_name}, {player_name}: flour-everywhere homemade pizza dough or a blindfolded snack taste-test?
83 | most_likely_to | normal | ALL_PLAYERS | chaotic 2
   weak card: Who is most likely to spoil a birthday surprise theme three days early by asking an overly specific hint question?
84 | would_you_rather | adult couples | PAIR | wholesome 3 | partners,spouses | {partner_name} | 2 options
   weak card: Would you rather spend a sunny weekend with {partner_name} learning pottery together or kayaking across a calm lake?
85 | truth_or_dare/dare | adult couples | MULTI_PAIR | mysterious 4 | partners,spouses
   weak card: Each partner exposes one unmistakable tell their own significant other flashes whenever plotting a surprise. Keep those poker faces sharp.
86 | never_have_i_ever | adult | ALL_PLAYERS | reckless 5 | friends,best_friends,partners,spouses
   weak card: Never have I ever bought a last-second flight or weekend cabin on pure adrenaline before checking my calendar twice.
87 | would_you_rather | teen | ALL_PLAYERS | chaotic 3 | 2 options
   weak card: Would you rather spend 24 hours texting strictly in ALL CAPS or only replying with dramatic voice notes?
88 | this_or_that | normal | ALL_PLAYERS | nostalgic 2 | 2 options
   weak card: Childhood dream: a slide from your bedroom to breakfast or a drawer that never ran out of stickers?
89 | wrong_answers_only | adult | ALL_PLAYERS | reckless 4 | friends,best_friends,partners,spouses
   weak card: Wrong answers only: what frantic three-word voicemail makes everyone at brunch silently check their pocket for their passport?
90 | rapid_fire | adult couples | PAIR | reckless 5 | partners,spouses | 10s timer
   weak card: 10s: daring first move or cheeky grin, mystery hotel or starlit tent, confess now or tease later?
