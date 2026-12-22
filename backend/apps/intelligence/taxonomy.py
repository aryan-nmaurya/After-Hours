from __future__ import annotations

import re

CREATIVE_CONCEPT_TAXONOMY: dict[str, dict[str, str]] = {
    "real_life_social_situations": {"label": "Real-Life Social Situations", "hook": "Relatable everyday social friction, group chats, outings, and hilarious party habits"},
    "unexpected_hypotheticals": {"label": "Unexpected Hypotheticals", "hook": "Fresh, oddly specific 'what-if' setups beyond stale superhero tropes"},
    "social_observations": {"label": "Social Observations", "hook": "Sharp humorous calls on quirky group habits everyone silently notices"},
    "creative_confessions": {"label": "Creative Confessions", "hook": "Low-harm spicy/awkward admissions with comedic payoff"},
    "improvisation": {"label": "Improvisation", "hook": "Spontaneous 15-second live skits, pitches, or verbal riffing"},
    "storytelling": {"label": "Storytelling", "hook": "Rapid cliffhanger stories or exaggerated origin anecdotes"},
    "acting_performances": {"label": "Acting & Performances", "hook": "Soap-opera monologues, mime acts, or dramatic recreations"},
    "quick_thinking": {"label": "Quick-Thinking Challenges", "hook": "Beat-the-clock creative answers under playful pressure"},
    "playful_debates": {"label": "Playful Debates", "hook": "Absurdly passionate 2-sided hills people will die on"},
    "predictions": {"label": "Predictions", "hook": "Predicting who breaks first, forgets first, or shines in weird futures"},
    "friendly_roasting": {"label": "Friendly Roasting", "hook": "Witty teasing of harmless contradictions without dignity harm"},
    "relationship_chemistry": {"label": "Relationship Chemistry", "hook": "Flirty cues, inside signals, unspoken tension, romantic timing"},
    "couple_competitions": {"label": "Couple Competitions", "hook": "Two+ couples racing in compatibility or affectionate mini-battles"},
    "team_competitions": {"label": "Team Competitions", "hook": "Pairs or subgroups scheming to outwit rival squads"},
    "group_dilemmas": {"label": "Group Dilemmas", "hook": "Collective tradeoffs where the circle has to pick a stance"},
    "mystery_suspense": {"label": "Mystery & Suspense", "hook": "Hidden motives, plot twists, unmasked bluffs, secret lore"},
    "hidden_information": {"label": "Hidden-Information Mechanics", "hook": "Whispered prompts, secret targets, or asymmetrical clues"},
    "bluffing": {"label": "Bluffing", "hook": "Deadpan lies, poker faces, believable tall tales"},
    "guessing": {"label": "Guessing", "hook": "Reading a partner or friend accurately under group scrutiny"},
    "memory_activities": {"label": "Memory-Based Activities", "hook": "Nostalgic callbacks, shared trips, school/college legends"},
    "reverse_questions": {"label": "Reverse Questions", "hook": "Flipping the script—guessing why the group picked you or defending the opposite"},
    "unexpected_comparisons": {"label": "Unexpected Comparisons", "hook": "Oddly accurate metaphors (e.g., comparing friends to red flags or snacks)"},
    "personality_challenges": {"label": "Personality-Based Challenges", "hook": "Calling out hyper-specific quirks, texting styles, or main-character delusion"},
    "fictional_scenarios": {"label": "Fictional Scenarios", "hook": "Heists, courtroom trials, sitcom episodes, or reality-show eliminations"},
    "creative_restrictions": {"label": "Creative Restrictions", "hook": "Answering without using common letters, smiling, or repeating nouns"},
    "surprise_twists": {"label": "Surprise Twists", "hook": "Unexpected rule flips mid-prompt that flip who gets spotlighted"},
}

MOOD_EXCELLENCE_BRIEFS: dict[str, str] = {
    "funny": "Trigger real belly laughs with vivid specifics, comedic timing, absurd social setups, and unexpected contrasts. Avoid flat or childish jokes.",
    "reckless": "High-anticipation, socially daring improvisations, harmless bold moves, or cheeky texts/confessions inside the room. Zero physical danger, alcohol, or coercion.",
    "savage": "Razor-sharp playful roasts built on relatable contradictions or friendly rivalry. Zero cruelty, body shaming, slurs, or personal trauma.",
    "chaotic": "Unpredictable plot twists, mock trials, absurd roles, and live improvisation that make players think 'where did THAT come from?!'",
    "romantic": "Genuine chemistry, playful couple memories, unspoken tension, and sweet/bold gestures. Avoid clichés like 'what was your first impression?'",
    "spicy": "Bold, flirtatious, mature 18+ chemistry and optional confirmed-couple intimacy. Zero partner-swapping, explicit acts, or forced pressure.",
    "awkward": "Hilarious second-hand embarrassment and relatable social cringes without traumatic or sensitive disclosures.",
    "mysterious": "Suspenseful bluffing, hidden motives, secret twists, and intriguing dilemmas — NEVER lazy superpower cliches.",
    "competitive": "Fast-paced rivalries, clear mini-game rules, couple-vs-couple showdowns, and bragging rights.",
    "deep": "Conversation-sparking questions with emotional nuance and surprise depth — avoid generic motivational-poster clichés.",
    "wholesome": "Heartwarming appreciation and insider bonds that stay lively and witty rather than cheesy or childish.",
    "nostalgic": "Vivid shared eras, college/school lore, weird childhood rituals adapted to players' ages and bonds.",
    "icebreaker": "Fresh, clever low-pressure starters that spark immediate banter — never boring job-interview 'favourite food' trivia.",
}

GAME_MECHANIC_BRIEFS: dict[str, str] = {
    "truth_or_dare": "Must cleanly fit Truth (bold confession/revelation) OR Dare (playable physical/verbal/social action right now in the room).",
    "never_have_i_ever": "First-person 'Never have I ever...' confession hook exposing relatable, juicy, or hilarious past habits.",
    "most_likely_to": "Group voting nomination starting with 'Who is most likely to...' where one clear personality quirk sparks debate.",
    "would_you_rather": "Tight binary dilemma ('Would you rather A or B?') with two vivid, funny, or tough English options.",
    "this_or_that": "Instant-reaction crisp binary preference ('A vs B') with witty, polarizing English options.",
    "rapid_fire": "Quick-fire 3-in-1 or 15-second rapid volley prompt designed for fast verbal reactions.",
    "five_second_rule": "Name 3 hyper-specific, hilarious items in 5 seconds ('Name 3 terrible excuses for...').",
    "hot_seat": "Focused rapid grilling of one spotlighted player by the group with playful pressure.",
    "wrong_answers_only": "Must start cleanly with 'Wrong answers only:' and invite absurdly wrong creative answers to a funny/spicy scenario.",
    "finish_the_sentence": "Punchy fill-in-the-blank setup ending with '...' for comedic or revealing group completions.",
    "two_truths_and_a_lie": "Creative specific theme ('Theme: ... — share two true stories and one believable bluff') that steers away from boring trivia.",
    "friendship_test": "Preference/memory prediction question about the active player with 4 fun English options (Normal/Teen only).",
}

# Restrict moods that do not naturally fit specific games
MOOD_GAME_COMPATIBILITY: dict[str, set[str]] = {
    "truth_or_dare": {"funny", "reckless", "savage", "chaotic", "romantic", "spicy", "awkward", "mysterious", "deep", "wholesome", "nostalgic", "icebreaker"},
    "never_have_i_ever": {"funny", "reckless", "savage", "romantic", "spicy", "awkward", "mysterious", "deep", "nostalgic", "icebreaker"},
    "most_likely_to": {"funny", "reckless", "savage", "chaotic", "romantic", "spicy", "awkward", "competitive", "wholesome", "mysterious"},
    "would_you_rather": {"funny", "reckless", "savage", "chaotic", "romantic", "spicy", "awkward", "deep", "mysterious", "wholesome"},
    "this_or_that": {"funny", "chaotic", "romantic", "spicy", "competitive", "nostalgic", "icebreaker", "wholesome"},
    "rapid_fire": {"funny", "reckless", "savage", "chaotic", "competitive", "romantic", "spicy", "icebreaker"},
    "five_second_rule": {"funny", "chaotic", "competitive", "awkward", "reckless", "savage", "icebreaker"},
    "hot_seat": {"funny", "savage", "reckless", "deep", "mysterious", "awkward", "romantic", "spicy"},
    "wrong_answers_only": {"funny", "chaotic", "savage", "reckless", "awkward", "spicy"},
    "finish_the_sentence": {"funny", "chaotic", "savage", "romantic", "awkward", "deep", "wholesome", "nostalgic"},
    "two_truths_and_a_lie": {"funny", "mysterious", "awkward", "nostalgic", "chaotic", "icebreaker", "deep"},
    "friendship_test": {"funny", "wholesome", "nostalgic", "icebreaker", "savage", "awkward"},
}


def extract_opening_pattern(text: str) -> str:
    cleaned = re.sub(r"\{[a-z0-9_]+\}", "{slot}", str(text or "").strip().lower())
    cleaned = re.sub(r"[^\w\s{}]", "", cleaned)
    words = cleaned.split()
    return " ".join(words[:4])[:64]
