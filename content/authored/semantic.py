"""Meaning-level repeat audit: group every card with its closest cards by sentence embedding.

    <venv with fastembed>/python content/authored/semantic.py pairs 0.86     # print sample pairs per score band
    <venv with fastembed>/python content/authored/semantic.py groups 0.86    # write review files of near cards

Runs locally (BAAI/bge-small-en-v1.5); no card text leaves the machine. Set FASTEMBED_CACHE to the model folder.
A reviewer decides what is a repeat: groups go to content/staging/repeats like the other repeat files.
"""

from __future__ import annotations

import json
import os
import random
import re
import sqlite3
import sys

import numpy as np
from fastembed import TextEmbedding

import concepts
import library

# Game openings would make every card of a game look alike, so only the idea is compared.
OPENINGS = re.compile(
    r"^(never have i ever|would you rather|who (in \{selected_subgroup\} )?is most likely to|which couple is most "
    r"likely to|wrong answers only:?|two truths and a lie:?|finish the sentence:?|name (3|three)|3 quick ones[^:]*:|"
    r"no thinking:)\s*", re.IGNORECASE)


def cards() -> list[dict]:
    """The staged library plus the hand-curated cards already in the database, which are never dropped."""
    out = library.final_cards()
    db = sqlite3.connect(f"file:{concepts.DB.as_posix()}?mode=ro", uri=True)
    rows = db.execute(
        "select t.canonical_key, t.game_id, l.prompt_text, l.options_localized from content_questiontemplate t "
        "join content_questionlocalization l on l.template_id = t.id where t.provenance = 'curated' "
        "and t.review_status in ('draft', 'approved') and l.locale = 'en' and l.is_archived = 0").fetchall()
    db.close()
    out += [{"entry": key, "game": game, "text": text, "options": json.loads(options or "[]"), "protected": True}
            for key, game, text, options in rows]
    return out


def idea(card: dict) -> str:
    text = OPENINGS.sub("", card["text"].strip())
    if card["game"] == "two_truths_and_a_lie":  # every card asks for the same thing; compare the theme only
        text = re.sub(r"(?i)\b(tell|share|give|offer|mix|invent)?\s*(two|2)\s+(truths?|true|real( ones)?)\b[^.:?]*?"
                      r"(lie|bluff|fake)\b|\b(share|hide) (two|one)\b|\b(one|a) lie\b", " ", text).strip(" :.,")
    text = re.sub(r"\{(partner_name|couple_\d_player_\d)\}", "your partner", text)
    text = re.sub(r"\{selected_subgroup\}", "the group", text)
    text = re.sub(r"\{[a-z0-9_]+\}", "you", text)
    return " ".join([text, *card["options"]])


def neighbours(all_cards: list[dict], threshold: float):
    """Every pair (i, j, score) with i < j whose ideas are at least `threshold` alike."""
    model = TextEmbedding("BAAI/bge-small-en-v1.5", cache_dir=os.environ["FASTEMBED_CACHE"])
    vectors = np.array(list(model.embed([idea(c) for c in all_cards], batch_size=128)), dtype=np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    for start in range(0, len(vectors), 2000):
        scores = vectors[start: start + 2000] @ vectors.T
        rows, columns = np.nonzero(scores >= threshold)
        for row, column in zip(rows.tolist(), columns.tolist(), strict=True):
            if start + row < column:
                yield start + row, column, float(scores[row, column])


def groups(threshold: float, per_file: int = 1300) -> None:
    all_cards = cards()
    near: dict[int, dict[int, float]] = {}
    for i, j, score in neighbours(all_cards, threshold):
        near.setdefault(i, {})[j] = score
        near.setdefault(j, {})[i] = score
    taken: set[int] = set()
    blocks = []
    for i in sorted(near, key=lambda n: (-len(near[n]), n)):
        if i in taken:
            continue
        group = [i, *sorted((j for j in near[i] if j not in taken), key=lambda j: -near[i][j])]
        if len(group) > 1:
            taken.update(group)
            blocks.append(group)
    for card in all_cards:
        if card.get("protected"):
            card["text"] = "(KEEP) " + card["text"]
    batch, size = [], 0
    for block in blocks:
        batch.append(block)
        size += len(block)
        if size >= per_file:
            library.write_repeat_file(all_cards, batch, headers=True)
            batch, size = [], 0
    if batch:
        library.write_repeat_file(all_cards, batch, headers=True)
    print(f"compared {len(all_cards):,} cards; {len(near):,} have a close neighbour; "
          f"{len(blocks):,} groups holding {len(taken):,} cards")


def sample(threshold: float) -> None:
    all_cards = cards()
    bands: dict[float, list] = {}
    for i, j, score in neighbours(all_cards, threshold):
        bands.setdefault(int(score * 50) / 50, []).append((i, j))
    for band in sorted(bands):
        print(f"--- {band:.2f}: {len(bands[band]):,} pairs")
        for i, j in random.Random(1).sample(bands[band], min(5, len(bands[band]))):
            print(f"  {all_cards[i]['text'][:80]}  ||  {all_cards[j]['text'][:80]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    command, value = sys.argv[1], float(sys.argv[2])
    {"pairs": sample, "groups": groups}[command](value)
