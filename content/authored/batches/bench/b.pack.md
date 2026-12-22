# Author pack b (67 cards)
Write one line per slot to `content/authored/batches/bench/b.txt` as `n|card text|option;option` (options only where the slot says so).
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
Then run: `backend/.venv/Scripts/python.exe content/authored/compact.py check bench b`
Fix only the lines it lists (collision = write a different idea), re-run until it says 0 problems, and stop.

## Slots
68 | would_you_rather | adult | ALL_PLAYERS | reckless 2 | 2 options | at: ice rink rental desk | twist: picking a teammate
69 | truth_or_dare/dare | adult | INDIVIDUAL | reckless 2 | funny adult | at: bakery before opening | twist: a rule invented on the spot
70 | would_you_rather | adult | ALL_PLAYERS | mysterious 2 | 2 options | at: lighthouse tour | twist: swapping roles
71 | hot_seat | adult | INDIVIDUAL | mysterious 2 | {player_name} | at: fishing pier | twist: a warning for newcomers
72 | truth_or_dare/truth | adult | INDIVIDUAL | mysterious 3 | deep intimate | at: silent reading hour | twist: a petty rivalry
73 | wrong_answers_only | adult couples | COUPLE_VS_COUPLE | chaotic 2 | couple vs couple competitions | partners,spouses | {couple_1_player_1} {couple_1_player_2} {couple_2_player_1} {couple_2_player_2} | at: spice stall | twist: a small kindness someone noticed
74 | rapid_fire | adult couples | PAIR | reckless 2 | romantic memories | partners,spouses | {player_name} {partner_name} | at: post office queue | twist: guessing from one clue
75 | most_likely_to | adult couples | ALL_PLAYERS | chaotic 2 | mixed group relationship | friends,best_friends,partners,spouses,colleagues,acquaintances | at: school canteen | twist: passing down an object
76 | truth_or_dare/truth | adult couples | PAIR | romantic 2 | romantic memories | partners,spouses | {player_name} {partner_name} | at: a village well | twist: a ceremony for something trivial
77 | hot_seat | adult couples | PAIR | reckless 3 | bold relationship questions | partners,spouses | {player_name} {partner_name} | at: a swimming lesson | twist: a superstition
78 | would_you_rather | adult couples | PAIR | mysterious 2 | relationship compatibility | partners,spouses | {player_name} {partner_name} | 2 options | at: a shared umbrella | twist: an unfair trade
79 | truth_or_dare/dare | adult couples | PAIR | reckless 3 | creative couple activities | partners,spouses | {player_name} {partner_name} | at: a printing shop | twist: a confident fake expert
80 | truth_or_dare/dare | adult couples | COUPLE_VS_COUPLE | chaotic 3 | couple vs couple competitions | partners,spouses | {couple_1_player_1} {couple_1_player_2} {couple_2_player_1} {couple_2_player_2} | at: community choir rehearsal | twist: getting caught mid-act
81 | rapid_fire | normal | INDIVIDUAL | funny 1 | {player_name} | at: night ghost tour | twist: a hidden talent
82 | friendship_test | normal | PAIR | funny 1 | siblings | {player_name} {sibling_name} | 4 options | at: bicycle repair stand | twist: an apology to a thing
83 | rapid_fire | normal | TEAM | competitive 2 | 40s timer | at: a vintage record fair | twist: a complaint to management
84 | finish_the_sentence | normal | INDIVIDUAL | wholesome 1 | siblings,parent_child,child_parent,relatives | at: a puppet stall | twist: a before-and-after reaction
85 | finish_the_sentence | normal | INDIVIDUAL | funny 2 | parent_child,child_parent | at: flower shop | twist: a misunderstanding that snowballs
86 | finish_the_sentence | normal | PAIR | funny 2 | friends,best_friends | {player_name} {friend_name} | at: a train-station piano | twist: negotiating terms
87 | truth_or_dare/dare | teen | PAIR | wholesome 2 | {player_name} {target_name} | at: ski lift | twist: an overconfident first try
88 | truth_or_dare/dare | teen | PAIR | funny 1 | {player_name} {target_name} | at: a cricket net practice | twist: a verdict after a short debate
89 | friendship_test | teen | PAIR | funny 1 | friends,best_friends,siblings | {player_name} {friend_name} | 4 options | at: a stamp collection | twist: a sales pitch nobody asked for
90 | this_or_that | teen | ALL_PLAYERS | icebreaker 1 | acquaintances,unspecified,friends | 2 options | at: pottery studio | twist: a nature-documentary narration
91 | would_you_rather | teen | ALL_PLAYERS | wholesome 1 | 2 options | at: blood donation chair | twist: a race with a silly handicap
92 | finish_the_sentence | teen | PAIR | deep 2 | siblings | {player_name} {sibling_name} | at: balcony bird visitor | twist: picking a teammate
93 | most_likely_to | teen | ALL_PLAYERS | chaotic 2 | at: thousand-piece jigsaw | twist: a rule invented on the spot
94 | five_second_rule | teen | INDIVIDUAL | awkward 2 | {player_name} | 5s timer | at: a bowling shoe desk | twist: swapping roles
95 | would_you_rather | teen | ALL_PLAYERS | chaotic 1 | 2 options | at: a broken escalator | twist: a warning for newcomers
96 | friendship_test | teen | PAIR | nostalgic 1 | friends,best_friends,siblings | {player_name} {friend_name} | 4 options | at: a wrong takeaway order | twist: a petty rivalry
97 | truth_or_dare/truth | teen | PAIR | wholesome 2 | {player_name} {target_name} | at: aquarium at feeding time | twist: a small kindness someone noticed
98 | never_have_i_ever | teen | ALL_PLAYERS | awkward 2 | at: automatic car wash | twist: guessing from one clue
99 | two_truths_and_a_lie | teen | INDIVIDUAL | mysterious 2 | {player_name} | at: karting pit lane | twist: passing down an object
100 | this_or_that | adult | ALL_PLAYERS | icebreaker 1 | acquaintances,unspecified,colleagues,friends | 2 options | at: paint-your-own cafe | twist: a ceremony for something trivial
101 | would_you_rather | adult | ALL_PLAYERS | funny 2 | funny adult | 2 options | at: farmers' auction | twist: a superstition
102 | truth_or_dare/dare | adult | PAIR | wholesome 2 | couple challenges | partners,spouses,best_friends | {player_name} {target_name} | at: planetarium | twist: an unfair trade
103 | finish_the_sentence | adult | PAIR | romantic 2 | deep intimate | partners,spouses | {player_name} {partner_name} | at: hardware shop aisle | twist: a confident fake expert
104 | would_you_rather | adult | ALL_PLAYERS | spicy 3 | romantic flirting | partners,spouses,unspecified | 2 options | at: tyre garage | twist: getting caught mid-act
105 | wrong_answers_only | adult | ALL_PLAYERS | spicy 3 | funny adult | partners,spouses,unspecified,friends | at: power cut | twist: a hidden talent
106 | truth_or_dare/truth | adult | PAIR | romantic 2 | dating experiences | partners,spouses | {partner_name} | at: photo booth | twist: an apology to a thing
107 | truth_or_dare/truth | adult | MULTI_PAIR | spicy 3 | multi couple group | partners,spouses | {couple_1_player_1} {couple_2_player_1} | at: lost-property counter | twist: a complaint to management
108 | truth_or_dare/dare | adult | PAIR | spicy 3 | romantic flirting | partners,spouses | {player_name} {partner_name} | at: hot-air balloon basket | twist: a before-and-after reaction
109 | truth_or_dare/dare | adult | PAIR | spicy 3 | couple challenges | partners,spouses | {player_name} {partner_name} | at: yoga class | twist: a misunderstanding that snowballs
110 | this_or_that | adult | ALL_PLAYERS | spicy 3 | romantic flirting | partners,spouses,unspecified | 2 options | at: optician's frame wall | twist: negotiating terms
111 | truth_or_dare/dare | adult | PAIR | spicy 3 | romantic flirting | partners,spouses | {player_name} {partner_name} | at: a kite that will not fly | twist: an overconfident first try
112 | rapid_fire | adult | PAIR | icebreaker 1 | acquaintances,unspecified,colleagues | {player_name} {target_name} | at: dog show | twist: a verdict after a short debate
113 | truth_or_dare/dare | adult couples | PAIR | spicy 5 | romantic dares kissing | partners,spouses | {player_name} {partner_name} | contact=lip_kiss (say optional) | at: cable car | twist: a sales pitch nobody asked for
114 | this_or_that | adult couples | ALL_PLAYERS | icebreaker 1 | relationship compatibility | partners,spouses | 2 options | at: sculpture park | twist: a nature-documentary narration
115 | truth_or_dare/dare | adult couples | MULTI_PAIR | romantic 2 | multi couple challenges | partners,spouses | at: a chess cafe | twist: a race with a silly handicap
116 | hot_seat | adult couples | PAIR | spicy 3 | bold relationship questions | partners,spouses | {player_name} {partner_name} | at: office fire drill | twist: picking a teammate
117 | hot_seat | adult couples | PAIR | funny 2 | relationship compatibility | partners,spouses | {player_name} {partner_name} | at: pedal boats | twist: a rule invented on the spot
118 | truth_or_dare/truth | adult couples | PAIR | romantic 2 | romantic memories | partners,spouses | {player_name} {partner_name} | at: orchard picking | twist: swapping roles
119 | hot_seat | adult couples | PAIR | awkward 3 | bold relationship questions | partners,spouses | {partner_name} | at: an ice cream van | twist: a warning for newcomers
120 | truth_or_dare/dare | adult couples | PAIR | wholesome 2 | creative couple activities | partners,spouses | {player_name} {partner_name} | at: cooking a relative's recipe by phone | twist: a petty rivalry
121 | truth_or_dare/truth | normal | ALL_PLAYERS | wholesome 1 | at: rooftop water tank repair | twist: a small kindness someone noticed
122 | two_truths_and_a_lie | normal | INDIVIDUAL | nostalgic 1 | {player_name} | at: petting farm | twist: guessing from one clue
123 | would_you_rather | normal | ALL_PLAYERS | deep 2 | 2 options | at: magic shop | twist: passing down an object
124 | most_likely_to | normal | ALL_PLAYERS | wholesome 1 | at: honey tasting | twist: a ceremony for something trivial
125 | five_second_rule | normal | INDIVIDUAL | icebreaker 1 | {player_name} | 5s timer | at: charity shop | twist: a superstition
126 | five_second_rule | normal | INDIVIDUAL | icebreaker 1 | {player_name} | 5s timer | at: antique weighing scale | twist: an unfair trade
127 | finish_the_sentence | teen | ALL_PLAYERS | wholesome 2 | at: a sari or suit alteration | twist: a confident fake expert
128 | never_have_i_ever | teen | ALL_PLAYERS | nostalgic 1 | at: vending machine standoff | twist: getting caught mid-act
129 | most_likely_to | teen | ALL_PLAYERS | wholesome 1 | at: tailor's fitting | twist: a hidden talent
130 | never_have_i_ever | teen | ALL_PLAYERS | deep 2 | at: allotment shed | twist: an apology to a thing
131 | would_you_rather | teen | ALL_PLAYERS | wholesome 1 | 2 options | at: a haunted-house queue | twist: a complaint to management
132 | friendship_test | teen | INDIVIDUAL | icebreaker 1 | {player_name} | 4 options | at: a kite festival | twist: a before-and-after reaction
133 | truth_or_dare/dare | teen | INDIVIDUAL | icebreaker 1 | at: recycling centre | twist: a misunderstanding that snowballs
134 | friendship_test | teen | INDIVIDUAL | nostalgic 1 | {player_name} | 4 options | at: driving range | twist: negotiating terms

## Already in the library (do not repeat these ideas)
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
- a kite festival: Pick the better Saturday plan: sunny kite-flying park afternoon or glowing / {player_name}, would you rather relive one overnight summer train journey with / Never have I ever yelled Kai Po Che from the terrace
- recycling centre: {player_name}, which excuse do you recycle whenever friends ask you to / Never have I ever tossed a fresh delivery box straight into / {selected_subgroup}, expose the single most recycled cancel-at-8-PM excuse you have used
- driving range: Which song makes you suddenly forget your actual vocal range the / Who is most likely to suggest a rustic camping weekend and / {player_name}, finish this: Whenever our home landline rang after dinner, everyone
