# Author pack c (66 cards)
Write one line per slot to `content/authored/batches/bench/c.txt` as `n|card text|option;option` (options only where the slot says so).
- Hand-write every card: short spoken English, a concrete action or choice, a payoff the table reacts to.
- The slot's setting and twist are your starting point. Make it natural; drop the twist if it would feel forced,
  but keep the setting. Never reuse one sentence shape more than three times.
- Game shapes: most_likely_to "Who is most likely to..."; never_have_i_ever "Never have I ever...";
  five_second_rule "name 3 ... in 5 seconds"; two_truths_and_a_lie must say two truths/one bluff (vary wording);
  wrong_answers_only invites absurd answers; finish_the_sentence ends with ___.
- Use exactly the name placeholders listed in the slot. MULTI_PAIR and COUPLE_VS_COUPLE are about couples
  answering or competing; say who wins and the tie rule on any contest.
- normal/teen: no dating pressure, alcohol or innuendo. Nothing coercive, humiliating, dangerous, illegal,
  or about private phone content. Sharing and performing are voluntary; contact is opt-in and says so.
- The safety filter matches single words ("fire", "loser", "climb out"): reword.
Then run: `backend/.venv/Scripts/python.exe content/authored/compact.py check bench c`
Fix only the lines it lists (collision = write a different idea), re-run until it says 0 problems, and stop.

## Slots
135 | two_truths_and_a_lie | teen | INDIVIDUAL | nostalgic 1 | {player_name} | at: rowing boat hire | twist: an overconfident first try
136 | would_you_rather | teen | ALL_PLAYERS | deep 2 | 2 options | at: driving lesson | twist: a verdict after a short debate
137 | truth_or_dare/truth | teen | ALL_PLAYERS | nostalgic 1 | at: ice rink rental desk | twist: a sales pitch nobody asked for
138 | hot_seat | teen | INDIVIDUAL | deep 2 | {player_name} | at: bakery before opening | twist: a nature-documentary narration
139 | two_truths_and_a_lie | teen | INDIVIDUAL | deep 2 | {player_name} | at: lighthouse tour | twist: a race with a silly handicap
140 | truth_or_dare/truth | adult | ALL_PLAYERS | nostalgic 1 | at: fishing pier | twist: picking a teammate
141 | truth_or_dare/dare | adult | INDIVIDUAL | wholesome 2 | at: silent reading hour | twist: a rule invented on the spot
142 | hot_seat | adult | INDIVIDUAL | deep 3 | deep intimate | {player_name} | at: spice stall | twist: swapping roles
143 | finish_the_sentence | adult | ALL_PLAYERS | nostalgic 1 | at: post office queue | twist: a warning for newcomers
144 | hot_seat | adult | INDIVIDUAL | deep 2 | deep intimate | {player_name} | at: school canteen | twist: a petty rivalry
145 | two_truths_and_a_lie | adult | INDIVIDUAL | nostalgic 2 | funny adult | {player_name} | at: a village well | twist: a small kindness someone noticed
146 | this_or_that | adult | ALL_PLAYERS | icebreaker 1 | 2 options | at: a swimming lesson | twist: guessing from one clue
147 | hot_seat | adult | INDIVIDUAL | deep 3 | deep intimate | {player_name} | at: a shared umbrella | twist: passing down an object
148 | would_you_rather | adult | ALL_PLAYERS | deep 2 | 2 options | at: a printing shop | twist: a ceremony for something trivial
149 | truth_or_dare/truth | adult | ALL_PLAYERS | deep 2 | deep intimate | at: community choir rehearsal | twist: a superstition
150 | never_have_i_ever | adult | ALL_PLAYERS | nostalgic 1 | at: night ghost tour | twist: an unfair trade
151 | two_truths_and_a_lie | adult | INDIVIDUAL | icebreaker 2 | funny adult | {player_name} | at: bicycle repair stand | twist: a confident fake expert
152 | this_or_that | adult | ALL_PLAYERS | icebreaker 1 | 2 options | at: a vintage record fair | twist: getting caught mid-act
153 | most_likely_to | adult couples | MULTI_PAIR | wholesome 1 | multi couple challenges | partners,spouses | at: a puppet stall | twist: a hidden talent
154 | truth_or_dare/dare | adult couples | PAIR | nostalgic 2 | creative couple activities | partners,spouses | {player_name} {partner_name} | at: flower shop | twist: an apology to a thing
155 | rapid_fire | adult couples | COUPLE_VS_COUPLE | icebreaker 1 | couple vs couple competitions | partners,spouses | {couple_1_player_1} {couple_1_player_2} {couple_2_player_1} {couple_2_player_2} | at: a train-station piano | twist: a complaint to management
156 | would_you_rather | adult couples | ALL_PLAYERS | deep 2 | couple romantic questions | partners,spouses | 2 options | at: ski lift | twist: a before-and-after reaction
157 | finish_the_sentence | adult couples | PAIR | deep 3 | couple romantic questions | partners,spouses | {player_name} {partner_name} | at: a cricket net practice | twist: a misunderstanding that snowballs
158 | truth_or_dare/truth | adult couples | ALL_PLAYERS | nostalgic 2 | mixed group relationship | partners,spouses,friends,best_friends | at: a stamp collection | twist: negotiating terms
159 | truth_or_dare/truth | adult couples | PAIR | nostalgic 2 | bold relationship questions | partners,spouses | {player_name} {partner_name} | at: pottery studio | twist: an overconfident first try
160 | truth_or_dare/dare | adult couples | COUPLE_VS_COUPLE | nostalgic 2 | couple vs couple competitions | partners,spouses | {couple_1_player_1} {couple_1_player_2} {couple_2_player_1} {couple_2_player_2} | at: blood donation chair | twist: a verdict after a short debate
161 | finish_the_sentence | normal | ALL_PLAYERS | funny 1 | at: balcony bird visitor | twist: a sales pitch nobody asked for
162 | most_likely_to | normal | ALL_PLAYERS | mysterious 2 | at: thousand-piece jigsaw | twist: a nature-documentary narration
163 | friendship_test | normal | ALL_PLAYERS | nostalgic 1 | {player_name} | 4 options | at: a bowling shoe desk | twist: a race with a silly handicap
164 | friendship_test | normal | ALL_PLAYERS | icebreaker 1 | {player_name} | 4 options | at: a broken escalator | twist: picking a teammate
165 | hot_seat | normal | INDIVIDUAL | mysterious 2 | at: a wrong takeaway order | twist: a rule invented on the spot
166 | most_likely_to | normal | ALL_PLAYERS | competitive 2 | at: aquarium at feeding time | twist: swapping roles
167 | hot_seat | teen | INDIVIDUAL | awkward 2 | at: automatic car wash | twist: a warning for newcomers
168 | truth_or_dare/dare | teen | INDIVIDUAL | reckless 2 | at: karting pit lane | twist: a petty rivalry
169 | would_you_rather | teen | ALL_PLAYERS | deep 2 | 2 options | at: paint-your-own cafe | twist: a small kindness someone noticed
170 | friendship_test | teen | ALL_PLAYERS | savage 2 | {player_name} | 4 options | at: farmers' auction | twist: guessing from one clue
171 | would_you_rather | teen | ALL_PLAYERS | savage 2 | 2 options | at: planetarium | twist: passing down an object
172 | finish_the_sentence | teen | ALL_PLAYERS | chaotic 2 | at: hardware shop aisle | twist: a ceremony for something trivial
173 | most_likely_to | teen | ALL_PLAYERS | wholesome 1 | at: tyre garage | twist: a superstition
174 | friendship_test | teen | ALL_PLAYERS | wholesome 1 | {player_name} | 4 options | at: power cut | twist: an unfair trade
175 | two_truths_and_a_lie | teen | ALL_PLAYERS | icebreaker 1 | at: photo booth | twist: a confident fake expert
176 | this_or_that | teen | ALL_PLAYERS | competitive 2 | 2 options | at: lost-property counter | twist: getting caught mid-act
177 | hot_seat | teen | INDIVIDUAL | deep 2 | at: hot-air balloon basket | twist: a hidden talent
178 | finish_the_sentence | teen | ALL_PLAYERS | savage 2 | {player_name} | at: yoga class | twist: an apology to a thing
179 | truth_or_dare/dare | teen | PAIR | funny 2 | {player_name} {target_name} | at: optician's frame wall | twist: a complaint to management
180 | five_second_rule | adult | ALL_PLAYERS | competitive 2 | funny adult | 5s timer | at: a kite that will not fly | twist: a before-and-after reaction
181 | truth_or_dare/dare | adult | INDIVIDUAL | funny 2 | funny adult | at: dog show | twist: a misunderstanding that snowballs
182 | truth_or_dare/truth | adult | INDIVIDUAL | deep 2 | deep intimate | at: cable car | twist: negotiating terms
183 | truth_or_dare/truth | adult | PAIR | mysterious 2 | {player_name} {target_name} | at: sculpture park | twist: an overconfident first try
184 | most_likely_to | adult | ALL_PLAYERS | romantic 2 | romantic flirting | friends,best_friends,partners,spouses,acquaintances | at: a chess cafe | twist: a verdict after a short debate
185 | would_you_rather | adult | ALL_PLAYERS | reckless 2 | bold personal | 2 options | at: office fire drill | twist: a sales pitch nobody asked for
186 | two_truths_and_a_lie | adult | ALL_PLAYERS | deep 2 | deep intimate | at: pedal boats | twist: a nature-documentary narration
187 | rapid_fire | adult | TEAM | chaotic 2 | funny adult | at: orchard picking | twist: a race with a silly handicap
188 | hot_seat | adult | INDIVIDUAL | romantic 2 | romantic flirting | friends,best_friends,partners,spouses,acquaintances | at: an ice cream van | twist: picking a teammate
189 | five_second_rule | adult | ALL_PLAYERS | reckless 2 | bold personal | 5s timer | at: cooking a relative's recipe by phone | twist: a rule invented on the spot
190 | hot_seat | adult | INDIVIDUAL | reckless 2 | bold personal | at: rooftop water tank repair | twist: swapping roles
191 | most_likely_to | adult | ALL_PLAYERS | wholesome 1 | at: petting farm | twist: a warning for newcomers
192 | rapid_fire | adult | PAIR | reckless 2 | bold personal | {target_name} {player_name} | at: magic shop | twist: a petty rivalry
193 | two_truths_and_a_lie | adult couples | PAIR | funny 2 | relationship compatibility | partners,spouses | {partner_name} {player_name} | at: honey tasting | twist: a small kindness someone noticed
194 | truth_or_dare/dare | adult couples | PAIR | funny 2 | creative couple activities | partners,spouses | {player_name} {partner_name} | at: charity shop | twist: guessing from one clue
195 | rapid_fire | adult couples | PAIR | romantic 2 | creative couple activities | partners,spouses | {player_name} {partner_name} | at: antique weighing scale | twist: passing down an object
196 | truth_or_dare/truth | adult couples | PAIR | spicy 3 | bold relationship questions | partners,spouses | {player_name} {partner_name} | at: a sari or suit alteration | twist: a ceremony for something trivial
197 | this_or_that | adult couples | MULTI_PAIR | competitive 2 | multi couple challenges | partners,spouses | 2 options | at: vending machine standoff | twist: a superstition
198 | rapid_fire | adult couples | COUPLE_VS_COUPLE | competitive 2 | couple vs couple competitions | partners,spouses | {couple_1_player_1} {couple_1_player_2} {couple_2_player_1} {couple_2_player_2} | at: tailor's fitting | twist: an unfair trade
199 | wrong_answers_only | adult couples | PAIR | funny 2 | couple romantic questions | partners,spouses | {partner_name} {player_name} | at: allotment shed | twist: a confident fake expert
200 | five_second_rule | adult couples | COUPLE_VS_COUPLE | competitive 2 | couple vs couple competitions | partners,spouses | {couple_1_player_1} {couple_1_player_2} {couple_2_player_1} {couple_2_player_2} | 5s timer | at: a haunted-house queue | twist: getting caught mid-act

## Already in the library (do not repeat these ideas)
- rowing boat hire: Would you rather write tiny wishes on paper boats in a / If I were hired to rename Monday mornings, I would officially / Never have I ever spent an entire rainy afternoon building a
- driving lesson: Looking back at past turning points, the hardest lesson {player_name} finally / Give a breathless LinkedIn-style keynote summarizing your most average weekend errand / Pitch the last snack you ate as an inspiring, wildly dramatic
- ice rink rental desk: Would you rather wobble around an outdoor ice-skating rink laughing or / Reopening one closed childhood spot: the neighborhood video rental shop or / Double-date verdict: would you rather share one tiny rental car across
- bakery before opening: Would you rather open a tiny weekend bakery together or host / Landing in a new city, are you the person walking straight / Rank bakery, snacks, and produce from instant joy to polite obligation.
- lighthouse tour: Creaky lighthouse stairs vs echoing underground cavern tour? / Would you rather spend an afternoon exploring an echoey botanical dome / Midnight lantern ghost tour vs timer-locked escape room?
- fishing pier: Pick the riskiest profile clue: guitar pose, fish photo, or podcast / Wrong answers only: why do people hold a fish in their / Would you rather slow dance in a candlelit loft surrounded by
- silent reading hour: Midnight guilty habit: silent kitchen snack raid or three-hour random rabbit-hole / Every group chat has one silent observer who reads everything and / In a dead-silent library reading hall, which accidental noise makes {target_name}
- spice stall: 20-second fest-stall pitch! Teams alternate shouting ridiculous food or game stall / Crispy onion pakoras with green chutney or lemon-spiced roasted corn on / {player_name}, 10 seconds: best pancake topping, worst cereal texture, and one
- post office queue: {player_name}, invent a club you would only attend for one meeting. / Airport boarding personality: stand first in queue or remain seated until / {player_name}, Theme: Airport queue blunders. Share two true moments and one
- school canteen: The undefeated lunch canteen combo from my school years was always / Who is most likely to invent a wild rumor about a / Making your crush laugh during a dead-quiet lecture vs getting invited
- a village well: Wandering a twinkling village fair at sunset or waking up early / Who is most likely to somehow get elected mayor of a / Would you rather ride an empty midnight train to a glowing
- a swimming lesson: Would you rather hide during hide-and-seek wearing jingling ankle bells or / Looking back at past turning points, the hardest lesson {player_name} finally / Give a breathless LinkedIn-style keynote summarizing your most average weekend errand
- a shared umbrella: Memory lane with {partner_name}: your first rainy walk sharing one umbrella / Would you rather share an umbrella during a light spring drizzle / More classic daydream moment: sharing one umbrella during a sudden drizzle
- a printing shop: {player_name}, film an imaginary advert for the most forgettable shop you / The real warning label printed across my dating history should honestly / Never have I ever walked into the neighborhood shop repeating my
- community choir rehearsal: Would you rather have your hiccups backed by a choir or / Would you rather have wildly wrong autocorrect forever or only communicate / The community puppet show has a spare role. Which would {player_name}
- night ghost tour: Midnight lantern ghost tour vs timer-locked escape room? / Late-night exit style: legendary ninja vanish or thirty-minute goodbye tour hugging / What strange late-night sound inside your home turned out to have
- bicycle repair stand: {player_name} and {target_name}, would you rather open a tiny neighborhood board-game / Record-scratch rant for 15 seconds like an angry TV chef critiquing / The official warning sign that my DIY repair is doomed is
- a vintage record fair: Unexpected free afternoon: homemade pizza competition with friends or thrifting cool / 18s: arcade high score or claw-machine heist, spooky story or wild / Finding one iconic vintage jacket for 150 rupees vs finding three
- a puppet stall: The community puppet show has a spare role. Which would {player_name} / Which effect should a cooking show add every time someone gets / 20-second fest-stall pitch! Teams alternate shouting ridiculous food or game stall
- flower shop: Which grown-up act of friendship feels way more priceless than flowers? / Family group forwards: sparkling rose flower gifs or miracle lemon-water remedies? / Which sweet little flower or plant gift would make {player_name} smile
- a train-station piano: When a train halts for twenty minutes at a tiny station, / {player_name}, on a summer train ride, which snack would {friend_name} buy / {player_name}, childhood train games: counting passing stations out loud or playing
- ski lift: Guided expedition deep inside glowing glacier ice caves or an off-grid / 10 seconds: go-to comfort takeout, ideal Friday bedtime, and top mood-lifting / Name 3 things that instantly turn a silent lift ride into
- a cricket net practice: 20-second turf blitz! Teams alternate shouting dramatic weekend football excuses after / Taking a breathless leap with zero safety net or orchestrating a / Your team gets one warmup before a ridiculous quiz final: practice
- a stamp collection: {player_name} and {partner_name}, choose one forgettable object from your first few / In 5s, name 3 kitchen gadgets that collect dust forever. / {target_name}, guess what tiny treasure {player_name} probably collected as a kid.
- pottery studio: Would you rather take four hilarious photo-booth prints with someone you / Couples showdown: synchronized karaoke duet or blindfolded pottery wheel challenge? / Classic twenties living phase: tiny solo shoebox studio or loud four-roommate
- blood donation chair: {player_name}'s blood pressure spikes fastest at work whenever an email starts / Never have I ever paid for a gym membership for an / Pick a piece of furniture and hold a one-line fundraiser for
- balcony bird visitor: {selected_subgroup}, show the rest of the table how a fictional visitor / Theme: Funny encounters with squirrels, dogs, or neighborhood birds. Share two / What's the most ridiculous noise a pet or local bird has
- thousand-piece jigsaw: During a thousand-piece jigsaw puzzle, what job does {player_name} instantly claim? / Fast vote: thousand-piece jigsaw on the table or a classic Sunday / Would you rather spend a cozy rainy afternoon solving a thousand-piece
- a bowling shoe desk: Would you rather sport crooked homemade bangs for a month or / Best sign a dinner party succeeded: zero food left inside the / Wrong answers only: Why are the shoes outside the sports hall
- a broken escalator: Which chaotic last-minute hangout escalated from grabbing fries into a three-hour / You know the weekend just escalated past zero chill when someone / {player_name}, 16 seconds: broken alarm, chaotic group chat, or mystery clue?
- a wrong takeaway order: Wrong answers only: This table has received a takeaway order addressed / Slow homemade Sunday brunch with mismatched mugs or spontaneous Friday takeaway / {player_name}, replay the funniest kitchen flop or takeaway mix-up with {partner_name}
- aquarium at feeding time: Towering dinosaur skeleton hall or a glowing underwater aquarium tunnel? / Never have I ever muted a friend's entire story feed because / How far down someone's social feed have you ever accidentally scrolled
- automatic car wash: If every elevator automatically played my personal entrance song, the hallway / The second a phone camera points at {player_name}, what is their / Never have I ever awkwardly sidestepped twice because an automatic sliding
- karting pit lane: Muddy capture-the-flag showdown vs indoor neon go-kart tournament? / Friday night showdown: glow-in-the-dark bowling or a chaotic go-kart rematch with / {player_name}, recall one hectic travel or hosting moment where you and
- paint-your-own cafe: Making a clever pop-up greeting card or painting bright thumbprint bookmarks / Wrong answers only: why do apartment walls receive three shiny coats / Painting a striped tie-dye shirt freehand or building a crooked cardboard
- farmers' auction: Saturday morning sync: early farmers-market stroll or sleeping past noon without / With {partner_name}: farmers market stroll with iced coffee or pancakes in / Auction off your single boldest spontaneous life skill in fast-talking auctioneer
- hardware shop aisle: {player_name}, three rapid picks: favorite aisle in a hardware store, chore / My strict unspoken rule whenever I push a shopping cart down / Who is most likely to daydream about a cinematic coffee-shop meet-cute
- tyre garage: What dusty unopened box in a closet or garage have you / If a brass elevator appeared in the garage with three unlabeled / Who is most likely to talk you into buying back your
- power cut: Board games by candlelight during a power cut or street cricket / {player_name}, in 5s, name 3 things you instantly check during a / During a sudden evening power cut at home, what is {target_name}'s
- photo booth: Better teenage keepsake box item: crumpled concert wristband taped inside a / Would you rather take four chaotic photo-booth strips with your crush / Would you rather keep a goofy four-frame photo booth print or
- lost-property counter: Which would cause more arguments if the lost property box started / In 5s, name 3 clothing items that quietly become shared property / 15s sync! Call out the closet piece that permanently becomes shared
- hot-air balloon basket: Giant indoor pillow obstacle sprint vs chaotic backyard water-balloon relay? / Would you rather share one picnic basket with the most careful / {player_name} and {target_name}: would you rather lift off in a sunrise
- yoga class: In 5s, name 3 excuses for muting a chaotic class group / In 5s, name 3 dramatic excuses for arriving thirty minutes late / Wrong answers only: what epic strategy game happens inside the lounge
- optician's frame wall: Would {player_name} and {partner_name} rather relive your very first evening together / Voice notes or rapid-fire text walls? / Four-square tournament on asphalt or wild tag across the playground climbing
- a kite that will not fly: Pick the better Saturday plan: sunny kite-flying park afternoon or glowing / Never have I ever yelled Kai Po Che from the terrace / {player_name}, perfect free afternoon with your favorite crew: puzzle table by
- dog show: Name three things you could put in a museum display to / Pick the boldest late excuse: Wi-Fi vanished, dog ate slides, or / {player_name}, name 3 silly things dogs get wildly excited about for
- cable car: What oddly specific hidden playlist lives on your phone that you / Wrong answers only: Where do the spare cables go after someone / {player_name} vs {target_name}: in 5 seconds name 3 crimes that lose
- sculpture park: Wrong answers only: How did {selected_subgroup} turn one simple fairy-light roll / Theme: parallel-parking epics — tell two true curb adventures and one / Parking pride: squeezing into a tight spot in six panicked moves
- a chess cafe: Fast-paced Carrom striker duels or a patient afternoon marathon of Chess? / Who is most likely to stare at a chess board for / {target_name}, guess {player_name}'s automatic drink order after walking into a crowded
- office fire drill: Hold a formal firing meeting for the piece of furniture that's / Voice notes or rapid-fire text walls? / Team pick: would you rather read morning-assembly news in slow motion
- pedal boats: {player_name} and {target_name}, would you rather get lost in an outdoor / Would you rather write tiny wishes on paper boats in a / Never have I ever spent an entire rainy afternoon building a
- orchard picking: Fast pick: keep a secret, break a tie, or flip a / Quick pick: squeaky boots, flipper shoes, or roller skates—pick one and / {player_name}, fast pick: who picks better music and who actually trusts
- an ice cream van: Which would take you back faster: the ice cream van tune / Wedding dessert showdown: piping hot gulab jamun or ice-cream scoop over / 10 seconds: best ice-cream cone, favorite backyard game, and top classic
- cooking a relative's recipe by phone: {player_name}, invent a clue a relative could leave inside a recipe / Theme: kitchen adventures — {player_name}, share two real cooking mishaps and / What is your most shameless excuse for still being awake scrolling
- rooftop water tank repair: Pitch a glass of plain tap water like it costs 500 / {player_name}, name 3 classic blunders that instantly tank a confident first / Record-scratch rant for 15 seconds like an angry TV chef critiquing
- petting farm: In 5s, name 3 overpriced things pet owners proudly buy anyway. / {player_name}, 10s: loudest snack, messiest hobby, and weirdest pet nickname? / In 5s, name 3 dramatic things pets do right after getting
- magic shop: Never have I ever walked into the neighborhood shop repeating my / In 5s, name 3 chores {partner_name} magically forgets exist on Sundays. / In 5s, name 3 snacks that magically vanish during late-night cram
- honey tasting: Hot cocoa with marshmallows or honey ginger tea on a chilly / Theme: Unexpected food pairings you genuinely swear by—like fries dipped in / Midnight trivia grudge match vs blindfolded taste-test showdown?
- charity shop: Never have I ever funded a gym membership for six straight / I knew the date was officially a charity event when they / Never have I ever paid for a gym membership for an
- antique weighing scale: Wrong answers only: why does the museum coat check weigh bags / You know I definitely overpacked for a weekend holiday trip because / On a scale from angel to winter burrito, how fiercely does
- a sari or suit alteration: {player_name}, first paycheck gift: buying a thoughtful sari or watch for / Test-driving a razor-sharp fictional alter-ego all evening or playing the calm / 15s: midnight drive or boutique suite, bold dare or secret confession,
- vending machine standoff: Wrong answers only: What actually powers the mysterious humming sound inside / Wrong answers only: Why do vending-machine chips cling to the spiral / Name three things you could say to heckle a vending machine
- tailor's fitting: At the neighborhood tailor shop, how does {target_name} describe the exact / {player_name}, if you had to plan a surprise Saturday hangout tailored / Harder to ignore: a tailored crisp button-down with sleeves rolled up
- allotment shed: The second we opened the creaky garden shed door, a hundred / Wrong answers only: why did someone rename the neighborhood Wi-Fi network
- a haunted-house queue: In 5s, name 3 terrible decisions characters always make inside haunted / Spinning drop-tower dare vs haunted carnival walkthrough? / Walk-through haunted maze vs 2 AM suspense movie marathon?
