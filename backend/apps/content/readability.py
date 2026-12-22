"""Plain-English check for cards read aloud by mixed groups, including second-language speakers.

A guideline measure, not a judge of quality: a plain card can still be dull, and
reviewers decide whether a flagged card is really hard to understand. The target
is about a Grade 5-7 reading level and a card understood in two or three seconds.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_WORD = re.compile(r"\{[a-z0-9_]+\}|[A-Za-z]+(?:['\u2019][A-Za-z]+)?")

HARD_WORDS = frozenset("""absurdly adrenaline aggressively alibi ambiance ambience aplomb audacious audacity banish
banter bestow brutally candlelit captivating ceremonial clandestine clandestinely commentary conjure
conspiratorial covert covertly coy curate dazzling deadpan decadent devour diplomacy dramatically effortlessly
elaborate embark enchanting enthusiastically escapade evoke exasperated extravagant feign feigning fervor
fiercely flamboyant flawlessly frantically genuinely grandiose gusto hilariously impeccable impromptu incredulous
indulge irresistible itinerary lavish luminous majestic manifesto mesmerizing meticulously mischievous
mysteriously nonchalant nostalgic opulent orchestrate outrageous pilgrimage proclaim propaganda quintessential
radiant relentlessly relish rendezvous reverie ridiculously sabotage sanctuary savor serenade serendipity
shamelessly solely solemn spontaneously stoic suspiciously testimony thwart tribunal unapologetic unbothered
unfiltered unforgettable unhinged unhurried unmistakable unspoken velvet verdict vivid whimsical""".split())


@dataclass(frozen=True)
class ReadingReport:
    words: int
    grade: float
    hard_words: list[str]
    level: str  # "plain", "check" or "rewrite"
    reasons: list[str]


def _syllables(word: str) -> int:
    word = word.lower()
    count = len(re.findall(r"[aeiouy]+", word))
    if word.endswith("e") and not word.endswith(("le", "ee")) and count > 1:
        count -= 1
    return max(count, 1)


def reading_report(text: str, options: list[str] | None = None) -> ReadingReport:
    tokens = _WORD.findall(text)
    words = len(tokens)
    # A player's name is one easy word, however long the placeholder is.
    syllables = sum(1 if token.startswith("{") else _syllables(token) for token in tokens)
    sentences = max(1, len(re.findall(r"[.!?]+(?=\s|$)", text.strip())))
    grade = round(0.39 * words / sentences + 11.8 * syllables / max(words, 1) - 15.59, 1)
    everything = " ".join([text, *(options or [])]).lower()
    hard = sorted({word for word in re.findall(r"[a-z]+", everything) if word in HARD_WORDS})

    reasons = []
    if words > 28:
        reasons.append(f"{words} words is too long")
    if words > 18 and grade >= 10:
        reasons.append(f"long sentence at grade {grade}")
    if len(hard) >= 2:
        reasons.append("hard words: " + ", ".join(hard))
    if reasons:
        return ReadingReport(words, grade, hard, "rewrite", reasons)
    if words > 20:
        reasons.append(f"{words} words")
    if grade >= 8 and words > 10:
        reasons.append(f"grade {grade}")
    if hard:
        reasons.append("hard word: " + hard[0])
    return ReadingReport(words, grade, hard, "check" if reasons else "plain", reasons)
