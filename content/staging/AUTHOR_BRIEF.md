# Writing cards for After Hours

A party game for friends, couples and families. You write cards that make a table laugh, gasp, argue,
confess or feel close. Many players speak English as a second language. Write each card yourself; never use
a script, template or loop to make wording.

## What makes a card good
- A real person at a party would ask it. Someone answers or does something, and the others react or join in.
- It opens a story, a debate, a vote, a performance or a sweet moment. A one-word answer and silence is bad.
- Plain spoken English, about 6-18 words, understood on first hearing. Surprise comes from the idea, not words.
- **Every card is a different idea.** Changing only the noun, place, person or game is a repeat. Never run a
  series ("most embarrassing thing at work / at school / on a date"). Do not reuse a sentence pattern more
  than a few times.
- Skip the worn-out ones: fly or be invisible, biggest fear, desert island, superpower, pineapple pizza,
  cats or dogs, skydiving, sushi.
- No forced scenarios ("you are a pirate at a tax office"), no rules bolted on, no long set-ups.

Good: "Who is most likely to wave back at someone who was not waving at them?" / "Never have I ever
pretended to know a song and sung the wrong words loudly." / "Would you rather have your laugh sound like a
goat, or sneeze glitter?" / "{player_name}, what lie did you keep up for far too long?"

## What reviewers have been rejecting (about half of all cards)
- Two flat preferences: "Swings or slides?", "Crusts on or off?", "remembered for cooking or jokes?".
- Random fantasy with nothing to argue about: "spaghetti for hair or marshmallows for toes?".
- Bland virtues and compliments: "make one person very happy or many people a little?".
- `mlt` that is a plain skill or habit: "Who is most likely to win sports day?".
What gets kept: something at stake between people at the table (pride, a small embarrassment, a friendship, a
partner, a parent), or a picture so specific that someone at the table is instantly named.
- wyr: "lose every board game or every argument to your partner?", "have your parents join your dance trend, or
  your slang?"
- tot: "Is a loud chewer worse than a slow walker?", "{player_name}, would {partner_name} say dishes tonight or
  dishes tomorrow?"
- mlt: "Who is most likely to give a perfect alibi before anyone accuses them?"

A script also rejects a card that opens with the same five words as four earlier cards, and near-repeats of
cards other writers made. Vary your openings and prefer unusual, specific ideas over the first one you think of.

Over 3,000 cards have been thrown out as repeats. Write at most two cards about any one object, place or
situation in your whole file, and move to a new one.

## File format
A section header, then one card per line: `mood|intensity|text|optionA;optionB|flags`
Leave trailing fields off. A card with flags but no options is `mood|intensity|text||flags`.

| header | game | the text must |
|---|---|---|
| `## truth` | Truth or Dare, truth | be one question |
| `## dare` | Truth or Dare, dare | be one quick, doable dare at the table |
| `## nhie` | Never Have I Ever | start "Never have I ever" |
| `## mlt` | Most Likely To | start "Who is most likely to" (couples: "Which couple is most likely to") |
| `## wyr` | Would You Rather | start "Would you rather", with 2 options |
| `## tot` | This or That | be a fast "A or B?" with 2 options; pick pairs people will argue about |
| `## rapid` | Rapid Fire | be a quick-answer prompt, e.g. "3 quick ones, no thinking: ..." |
| `## five` | 5 Second Rule | say "name 3 ..." |
| `## hot` | Hot Seat | be a spotlight question the group would love to ask one person |
| `## wrong` | Wrong Answers Only | start "Wrong answers only:" |
| `## finish` | Finish the Sentence | end with ___ |
| `## ttl` | Two Truths and a Lie | ask for two truths and one lie about a theme, with the word "lie" |
| `## ft` | Friendship Test | ask players to guess what a friend would choose, with 2-4 options |

Choice games (wyr, tot, ft) need the options field: `funny|2|Tea or coffee?|Tea;Coffee`.

## Allowed moods per game
truth/dare: funny reckless savage chaotic romantic spicy awkward mysterious deep wholesome nostalgic icebreaker
nhie: funny reckless savage romantic spicy awkward mysterious deep nostalgic icebreaker
mlt: funny reckless savage chaotic romantic spicy awkward competitive wholesome mysterious
wyr: funny reckless savage chaotic romantic spicy awkward deep mysterious wholesome
tot: funny chaotic romantic spicy competitive nostalgic icebreaker wholesome
rapid: funny reckless savage chaotic competitive romantic spicy icebreaker
five: funny chaotic competitive awkward reckless savage icebreaker
hot: funny savage reckless deep mysterious awkward romantic spicy
wrong: funny chaotic savage reckless awkward spicy
finish: funny chaotic savage romantic awkward deep wholesome nostalgic
ttl: funny mysterious awkward nostalgic chaotic icebreaker deep
ft: funny wholesome nostalgic icebreaker savage awkward
"reckless" means socially bold, never physically risky. "savage" is a playful roast among friends.

## Age groups (by file name)
- `normal_` family with children: intensity 1-2. No romantic, spicy or reckless mood. No dating, police.
- `teen_` intensity 1-3. No romantic or spicy mood, no dating, kissing, crushes or body talk.
- `adult_` 18+: intensity 1-5. Flirty, romantic and bold are welcome, plus plenty of non-romantic cards.
- `rel_` adult couples only: every card is about couples or partners. Flirt, tease, compatibility, memories,
  couple vs couple, optional affection.

## Never
Alcohol, drugs, smoking, shots; phone content, messages, photos or posting; strangers, going outside,
property; pain, food stunts, undressing, body shaming; illegal acts; anything coercive or humiliating;
swapping partners or flirting with someone else's partner.
A filter matches single words, so do not use: fire, roof, balcony, traffic, shot, drunk, beer, smoke, ugly,
loser, stupid, trash, disgusting, pathetic, strip, naked.

## Who plays (placeholders)
No name = whole group (or whoever drew it). `{player_name}` = one chosen player. `{player_name}` +
`{target_name}` = two players. `{partner_name}` with `{player_name}` = a couple. `{sibling_name}` = brother
or sister. `{couple_1_player_1} {couple_1_player_2} {couple_2_player_1} {couple_2_player_2}` = two couples
competing (say who wins). No other placeholders.
Flags: `bf` best friends, `sib` siblings, `fam` family, `acq` classmates or new people, `couple` couples,
`multi` each couple does it separately, `team` teams.
Use these in a fair share of cards so every kind of group is served.
Contact flags (adults only): `light`, `hug`, `cheek` (intensity 4+), `lip` (intensity 5). A contact card must
be a couple card, contain the word "optional" or "skip", and with `multi` say "each couple".

## Working
Write to the file you were given in chunks of about 200 cards (first chunk with Write, then append with Bash
heredoc), so nothing is lost if you are stopped. Do not read other cards, the database or the repository.
Do not run checks. When finished, reply with one line: how many cards you wrote.
