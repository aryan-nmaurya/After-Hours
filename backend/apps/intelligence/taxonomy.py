from __future__ import annotations

import re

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
