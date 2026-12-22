# Author pack a (67 cards)
Write one line per slot to `content/authored/batches/bench/a.txt` as `n|card text|option;option` (options only where the slot says so).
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
Then run: `backend/.venv/Scripts/python.exe content/authored/compact.py check bench a`
Fix only the lines it lists (collision = write a different idea), re-run until it says 0 problems, and stop.

## Slots
1 | two_truths_and_a_lie | normal | INDIVIDUAL | icebreaker 1 | at: lighthouse tour | twist: a small kindness someone noticed
2 | most_likely_to | normal | ALL_PLAYERS | funny 1 | at: fishing pier | twist: guessing from one clue
3 | finish_the_sentence | normal | INDIVIDUAL | funny 1 | at: silent reading hour | twist: passing down an object
4 | truth_or_dare/dare | normal | INDIVIDUAL | funny 1 | at: spice stall | twist: a ceremony for something trivial
5 | truth_or_dare/truth | normal | INDIVIDUAL | funny 1 | at: post office queue | twist: a superstition
6 | most_likely_to | normal | ALL_PLAYERS | savage 2 | at: school canteen | twist: an unfair trade
7 | would_you_rather | normal | ALL_PLAYERS | awkward 2 | 2 options | at: a village well | twist: a confident fake expert
8 | finish_the_sentence | teen | INDIVIDUAL | savage 2 | at: a swimming lesson | twist: getting caught mid-act
9 | five_second_rule | teen | INDIVIDUAL | savage 2 | {player_name} | 5s timer | at: a shared umbrella | twist: a hidden talent
10 | hot_seat | teen | INDIVIDUAL | savage 2 | {player_name} | at: a printing shop | twist: an apology to a thing
11 | two_truths_and_a_lie | teen | INDIVIDUAL | awkward 1 | at: community choir rehearsal | twist: a complaint to management
12 | finish_the_sentence | teen | INDIVIDUAL | funny 2 | at: night ghost tour | twist: a before-and-after reaction
13 | friendship_test | teen | INDIVIDUAL | savage 2 | friends,best_friends,siblings,acquaintances | {player_name} | 4 options | at: bicycle repair stand | twist: a misunderstanding that snowballs
14 | rapid_fire | teen | INDIVIDUAL | chaotic 2 | at: a vintage record fair | twist: negotiating terms
15 | rapid_fire | teen | INDIVIDUAL | savage 2 | at: a puppet stall | twist: an overconfident first try
16 | most_likely_to | teen | ALL_PLAYERS | savage 2 | at: flower shop | twist: a verdict after a short debate
17 | this_or_that | teen | ALL_PLAYERS | competitive 1 | 2 options | at: a train-station piano | twist: a sales pitch nobody asked for
18 | friendship_test | teen | INDIVIDUAL | funny 1 | {player_name} | 4 options | at: ski lift | twist: a nature-documentary narration
19 | truth_or_dare/dare | teen | INDIVIDUAL | awkward 2 | at: a cricket net practice | twist: a race with a silly handicap
20 | rapid_fire | teen | INDIVIDUAL | funny 1 | at: a stamp collection | twist: picking a teammate
21 | rapid_fire | adult | ALL_PLAYERS | savage 3 | bold personal | at: pottery studio | twist: a rule invented on the spot
22 | hot_seat | adult | INDIVIDUAL | funny 2 | funny adult | {player_name} | at: blood donation chair | twist: swapping roles
23 | never_have_i_ever | adult | ALL_PLAYERS | funny 2 | bold personal | at: balcony bird visitor | twist: a warning for newcomers
24 | most_likely_to | adult | ALL_PLAYERS | savage 2 | funny adult | at: thousand-piece jigsaw | twist: a petty rivalry
25 | rapid_fire | adult | INDIVIDUAL | funny 1 | at: a bowling shoe desk | twist: a small kindness someone noticed
26 | this_or_that | adult | ALL_PLAYERS | nostalgic 1 | funny adult | 2 options | at: a broken escalator | twist: guessing from one clue
27 | wrong_answers_only | adult | ALL_PLAYERS | savage 2 | funny adult | at: a wrong takeaway order | twist: passing down an object
28 | most_likely_to | adult | ALL_PLAYERS | savage 2 | funny adult | at: aquarium at feeding time | twist: a ceremony for something trivial
29 | five_second_rule | adult | INDIVIDUAL | funny 1 | funny adult | 5s timer | at: automatic car wash | twist: a superstition
30 | wrong_answers_only | adult | ALL_PLAYERS | awkward 2 | funny adult | at: karting pit lane | twist: an unfair trade
31 | this_or_that | adult | ALL_PLAYERS | funny 1 | 2 options | at: paint-your-own cafe | twist: a confident fake expert
32 | would_you_rather | adult | ALL_PLAYERS | savage 2 | funny adult | 2 options | at: farmers' auction | twist: getting caught mid-act
33 | rapid_fire | adult couples | MULTI_PAIR | savage 3 | multi couple challenges | partners,spouses | at: planetarium | twist: a hidden talent
34 | this_or_that | adult couples | ALL_PLAYERS | nostalgic 2 | relationship compatibility | partners,spouses | 2 options | at: hardware shop aisle | twist: an apology to a thing
35 | finish_the_sentence | adult couples | PAIR | funny 2 | creative couple activities | partners,spouses | {player_name} {partner_name} | at: tyre garage | twist: a complaint to management
36 | five_second_rule | adult couples | PAIR | funny 2 | couple romantic questions | partners,spouses | {player_name} {partner_name} | 5s timer | at: power cut | twist: a before-and-after reaction
37 | hot_seat | adult couples | PAIR | awkward 2 | romantic memories | partners,spouses | {player_name} {partner_name} | at: photo booth | twist: a misunderstanding that snowballs
38 | would_you_rather | adult couples | INDIVIDUAL | funny 2 | creative couple activities | partners,spouses | 2 options | at: lost-property counter | twist: negotiating terms
39 | never_have_i_ever | adult couples | ALL_PLAYERS | spicy 3 | mixed group relationship | friends,best_friends,partners,spouses | at: hot-air balloon basket | twist: an overconfident first try
40 | most_likely_to | adult couples | ALL_PLAYERS | awkward 2 | relationship compatibility | partners,spouses,friends,best_friends | at: yoga class | twist: a verdict after a short debate
41 | five_second_rule | normal | INDIVIDUAL | chaotic 1 | 5s timer | at: optician's frame wall | twist: a sales pitch nobody asked for
42 | hot_seat | normal | INDIVIDUAL | mysterious 2 | {player_name} | at: a kite that will not fly | twist: a nature-documentary narration
43 | truth_or_dare/dare | normal | ALL_PLAYERS | chaotic 2 | at: dog show | twist: a race with a silly handicap
44 | truth_or_dare/dare | normal | INDIVIDUAL | chaotic 1 | at: cable car | twist: picking a teammate
45 | most_likely_to | normal | ALL_PLAYERS | mysterious 1 | at: sculpture park | twist: a rule invented on the spot
46 | would_you_rather | normal | ALL_PLAYERS | chaotic 1 | 2 options | at: a chess cafe | twist: swapping roles
47 | truth_or_dare/truth | normal | INDIVIDUAL | mysterious 2 | at: office fire drill | twist: a warning for newcomers
48 | most_likely_to | teen | ALL_PLAYERS | reckless 2 | at: pedal boats | twist: a petty rivalry
49 | hot_seat | teen | INDIVIDUAL | reckless 2 | {player_name} | at: orchard picking | twist: a small kindness someone noticed
50 | would_you_rather | teen | ALL_PLAYERS | reckless 2 | 2 options | at: an ice cream van | twist: guessing from one clue
51 | hot_seat | teen | INDIVIDUAL | reckless 2 | {player_name} | at: cooking a relative's recipe by phone | twist: passing down an object
52 | rapid_fire | teen | INDIVIDUAL | reckless 2 | {player_name} | at: rooftop water tank repair | twist: a ceremony for something trivial
53 | two_truths_and_a_lie | teen | INDIVIDUAL | chaotic 2 | at: petting farm | twist: a superstition
54 | truth_or_dare/truth | teen | INDIVIDUAL | mysterious 1 | at: magic shop | twist: an unfair trade
55 | never_have_i_ever | teen | ALL_PLAYERS | mysterious 1 | at: honey tasting | twist: a confident fake expert
56 | never_have_i_ever | teen | ALL_PLAYERS | reckless 2 | at: charity shop | twist: getting caught mid-act
57 | five_second_rule | teen | INDIVIDUAL | chaotic 1 | 5s timer | at: antique weighing scale | twist: a hidden talent
58 | wrong_answers_only | teen | ALL_PLAYERS | chaotic 2 | at: a sari or suit alteration | twist: an apology to a thing
59 | truth_or_dare/dare | teen | INDIVIDUAL | chaotic 2 | at: vending machine standoff | twist: a complaint to management
60 | truth_or_dare/dare | adult | INDIVIDUAL | chaotic 2 | funny adult | at: tailor's fitting | twist: a before-and-after reaction
61 | most_likely_to | adult | ALL_PLAYERS | chaotic 2 | funny adult | at: allotment shed | twist: a misunderstanding that snowballs
62 | rapid_fire | adult | INDIVIDUAL | chaotic 2 | funny adult | {player_name} | at: a haunted-house queue | twist: negotiating terms
63 | hot_seat | adult | INDIVIDUAL | awkward 2 | awkward confessions | {player_name} | at: a kite festival | twist: an overconfident first try
64 | wrong_answers_only | adult | ALL_PLAYERS | reckless 2 | at: recycling centre | twist: a verdict after a short debate
65 | never_have_i_ever | adult | ALL_PLAYERS | reckless 2 | funny adult | at: driving range | twist: a sales pitch nobody asked for
66 | five_second_rule | adult | INDIVIDUAL | reckless 2 | awkward confessions | 5s timer | at: rowing boat hire | twist: a nature-documentary narration
67 | would_you_rather | adult | ALL_PLAYERS | reckless 3 | bold personal | 2 options | at: driving lesson | twist: a race with a silly handicap

## Already in the library (do not repeat these ideas)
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
- rowing boat hire: Would you rather write tiny wishes on paper boats in a / If I were hired to rename Monday mornings, I would officially / Never have I ever spent an entire rainy afternoon building a
- driving lesson: Looking back at past turning points, the hardest lesson {player_name} finally / Give a breathless LinkedIn-style keynote summarizing your most average weekend errand / Pitch the last snack you ate as an inspiring, wildly dramatic
