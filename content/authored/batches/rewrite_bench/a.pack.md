# Rewrite pack a (30 cards)
Each card below was judged weak or too hard to read (marked). Write one better card for the same slot to `content/authored/batches/rewrite_bench/a.txt` as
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
Then run: `backend/.venv/Scripts/python.exe content/authored/compact.py check rewrite_bench a`
Fix only the lines it lists (a collision means write a different idea), re-run until 0 problems, and stop.

1 | this_or_that | normal | ALL_PLAYERS | competitive 1 | 2 options
   weak card: Pick your game-night superpower: winning every trivia tie-breaker or landing every wild charade?
2 | never_have_i_ever | adult | ALL_PLAYERS | deep 3
   weak card: Never have I ever outgrown an old version of myself so completely that looking at photos from four years ago feels like reading a stranger's biography.
3 | rapid_fire | adult | INDIVIDUAL | romantic 3 | friends,best_friends,partners,spouses | {player_name}
   weak card: {player_name}, quick picks: a dreamy destination for two, the ideal late-night dessert to share, and one rule that makes the trip unforgettable.
4 | most_likely_to | teen | ALL_PLAYERS | competitive 3
   good idea but too hard to read; keep the idea, simplify: Who is most likely to rewrite the gully-cricket rulebook mid-over purely because they brought the only good rubber ball and wooden bat?
5 | truth_or_dare/truth | adult | PAIR | deep 4 | friends,best_friends,siblings,partners,spouses | {player_name} {target_name}
   weak card: {player_name}, what is one honest worry about your future you've only trusted {target_name} enough to hint at?
6 | truth_or_dare/dare | adult couples | PAIR | romantic 3 | partners,spouses | {player_name} {partner_name}
   good idea but too hard to read; keep the idea, simplify: {player_name}, look at {partner_name} and make one concrete tiny promise for this coming week — something you will actually do just to make their mornings lighter.
7 | truth_or_dare/truth | adult | PAIR | wholesome 2 | siblings | {player_name} {sibling_name}
   good idea but too hard to read; keep the idea, simplify: {player_name}, tell {sibling_name} about a time they let you go first and it mattered more than they realized. If you can't remember one, tell them when you would gladly return the favor.
8 | most_likely_to | adult couples | MULTI_PAIR | funny 3 | partners,spouses
   weak card: Which couple is most likely to turn a simple dinner invitation into an enthusiastic three-hour debate over dessert?
9 | friendship_test | teen | PAIR | wholesome 2 | friends,best_friends,siblings | {target_name} {player_name} | 4 options
   weak card: {target_name}, which late-night craving makes {player_name} drop everything and rally the group?
10 | hot_seat | normal | INDIVIDUAL | awkward 2 | {player_name}
   weak card: {player_name}, tell the story of the one homemade meal you proudly served that turned out way weirder than the recipe promised.
11 | never_have_i_ever | teen | ALL_PLAYERS | funny 2
   good idea but too hard to read; keep the idea, simplify: Never have I ever cracked up during a serious class moment and frantically pretended to cough to hide the giggles.
12 | rapid_fire | adult couples | COUPLE_VS_COUPLE | competitive 3 | partners,spouses | 15s timer
   weak card: 15 seconds: who picks trailers, who falls asleep first, who rewinds plots?
13 | two_truths_and_a_lie | adult couples | PAIR | deep 3 | partners,spouses | {partner_name}
   weak card: Theme: Places to take {partner_name} — name two you truly want to show them and one you're inventing.
14 | truth_or_dare/dare | adult couples | MULTI_PAIR | romantic 3 | partners,spouses | {couple_1_player_1} {couple_1_player_2} {couple_2_player_1} {couple_2_player_2}
   good idea but too hard to read; keep the idea, simplify: {couple_1_player_1} & {couple_1_player_2} and {couple_2_player_1} & {couple_2_player_2}: each couple reveals their own partner's sweetest nickname and acts out the dramatic origin story in five seconds.
15 | friendship_test | teen | PAIR | icebreaker 1 | acquaintances | {player_name} | 4 options
   weak card: If the start of a club meeting is delayed, what would {player_name} look for first?
16 | never_have_i_ever | teen | ALL_PLAYERS | savage 3
   good idea but too hard to read; keep the idea, simplify: Never have I ever mocked a wildly popular chart song in front of friends and then looped it on full volume with headphones the same evening.
17 | never_have_i_ever | adult | ALL_PLAYERS | mysterious 5 | friends,best_friends,partners,spouses
   weak card: Never have I ever guarded someone else's massive secret for years even while the rumor mill blamed the wrong person.
18 | wrong_answers_only | adult couples | MULTI_PAIR | chaotic 3 | partners,spouses
   weak card: Wrong answers only: what mystery invitation makes your own partner race straight to the front door on a Friday night?
19 | never_have_i_ever | adult couples | PAIR | nostalgic 3 | partners,spouses | {partner_name}
   good idea but too hard to read; keep the idea, simplify: Never have I ever stretched a five-minute goodbye at {partner_name}'s front door into an extra forty minutes leaning against the railing.
20 | never_have_i_ever | adult | ALL_PLAYERS | nostalgic 3
   good idea but too hard to read; keep the idea, simplify: Never have I ever owned a rickety old appliance, bike, or car that needed a weirdly specific tap or wiggle to turn on every morning.
21 | most_likely_to | adult | ALL_PLAYERS | reckless 4 | friends,best_friends,partners,spouses
   good idea but too hard to read; keep the idea, simplify: Who is most likely to breeze into the exclusive corner of a packed house party relying purely on posture and zero invitation?
22 | friendship_test | normal | INDIVIDUAL | nostalgic 1 | friends,best_friends | {player_name} | 4 options
   weak card: Walking into a bustling game arcade, which machine pulls {player_name} straight over first?
23 | hot_seat | teen | INDIVIDUAL | awkward 2
   weak card: Which game rule did you have to ask someone to repeat because your strategy made no sense once you actually heard it?
24 | never_have_i_ever | normal | ALL_PLAYERS | mysterious 2
   weak card: Never have I ever pulled a thin bedsheet right over my ears because I was completely sure it worked as invisible noise-proof armor.
25 | never_have_i_ever | adult | ALL_PLAYERS | nostalgic 1
   weak card: Never have I ever hung something on a blank apartment wall and accidentally made it look more like a waiting room.
26 | rapid_fire | teen | TEAM | competitive 3
   weak card: One team says a color. The other names something of that color, then calls out a fresh color. A wrong match loses the point.
27 | rapid_fire | adult couples | PAIR | spicy 4 | partners,spouses | {player_name} {partner_name}
   weak card: {player_name}, ask {partner_name} three quick-answer questions right now: your best outfit on them, the boldest compliment they'd love tonight, and one surprise date they'd instantly say yes to.
28 | never_have_i_ever | adult | ALL_PLAYERS | deep 4
   weak card: Never have I ever sat on an overnight train berth watching dark stations flash by and felt grateful for the stranger who shared snacks or a charger.
29 | rapid_fire | adult | INDIVIDUAL | chaotic 5 | 15s timer
   weak card: Truth or bluff, mystery door or open stage, whisper or spotlight—pick instantly!
30 | rapid_fire | teen | INDIVIDUAL | chaotic 3 | {player_name} | 15s timer
   weak card: {player_name}, 15 seconds! Pitch a dramatic onstage comeback line after tripping over the mic stand during a campus talent show!
