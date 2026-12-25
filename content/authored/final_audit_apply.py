"""Stage-2 editorial rewrite & polish pass on content/staging/final_audit/staging.sqlite3.

Targets:
- All 3 near-duplicate pairs (replaced with distinct, entertaining questions).
- Long / wordy (>22w) CvC, Rapid Fire, Hot Seat, NHIE, and MLT cards.
- Remaining ESL hard words & obscure British idioms / AI filler phrases.
- Preserves exact {placeholders}, safety/family/age rules, quotas, and zero duplicates.
"""

from __future__ import annotations

import collections
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
BACKEND = ROOT / "backend"
AUDIT_DIR = ROOT / "content" / "staging" / "final_audit"
STAGING_DB = AUDIT_DIR / "staging.sqlite3"
CHANGELOG_PATH = AUDIT_DIR / "final_audit_changes.jsonl"

sys.path.insert(0, str(BACKEND))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "afterhours.settings")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{STAGING_DB.as_posix()}")
import django  # noqa: E402

django.setup()

from apps.content.readability import reading_report  # noqa: E402

# Direct hand-crafted rewrites (key -> (new_prompt_text, new_options_or_None, reason))
MANUAL_REWRITES: dict[str, tuple[str, list[str] | None, str]] = {
    # --- 3 NEAR DUPLICATES ---
    "ag6_adult_w4a_00674": (
        "Name 3 things someone says when they are secretly jealous!",
        None,
        "near_dup_replacement",
    ),
    "ag6_rel_top2_00052": (
        "Which couple is most likely to argue over which movie they watched on their first date?",
        None,
        "near_dup_replacement",
    ),
    "ag6_adult_w1a_00219": (
        "What small thing makes you feel instantly safe with someone?",
        None,
        "near_dup_replacement",
    ),
    # --- LONG / WORDY CvC & GAME CARDS ---
    "ag6_rel_cvc1_00019": (
        "Both partners secretly name your biggest win this year. Matches win!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00037": (
        "One partner guides, the other draws a house with eyes closed. Best house wins!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00042": (
        "Guess what worried your partner most this month. Right guess wins!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00059": (
        "Walk to your partner with a book on your head. Faster couple wins!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00066": (
        "{couple_1_player_1} and {couple_2_player_1}, explain your partner's job like you're talking to a kid!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00069": (
        "Write a 2-line love poem together without peeking. Group picks the winner!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00086": (
        "Both partners shout a dream trip place on 3. Matches win!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00110": (
        "Say a random word together on 3 until you match. Fewest tries wins!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00136": (
        "Tell a fake story of how you met, one line each. First couple to laugh loses!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00138": (
        "Guess your partner's dream job as a kid. Right couple wins!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00162": (
        "Share one sweet thing your partner did for your family. Group votes!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00178": (
        "Act out a silent scene called 'who left this here?' Group picks the funniest!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00241": (
        "On 3, point at the biggest trouble-maker object in your house. Matches win!",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00410": (
        "Wrong answers only: what happens if your partner runs the house for one day?",
        None,
        "simplify_long_cvc",
    ),
    "ag6_rel_cvc1_00340": (
        "{couple_1_player_1} and {couple_2_player_1}, rate your partner's parking and patience out of 10. Partners guess your score!",
        None,
        "simplify_long_cvc",
    ),
    "ag4_w02_soc_119": (
        "Who is most likely to start washing dishes at a party before dinner even ends?",
        None,
        "simplify_long",
    ),
    "ag4_w02_soc_124": (
        "Who is most likely to keep extra blankets and toothbrushes ready for any friend?",
        None,
        "simplify_long",
    ),
    "ag4_w03_com_125": (
        "Who is most likely to say 'I am over them' and reply to their text in 2 seconds?",
        None,
        "simplify_long",
    ),
    "ag4_w02_soc_182": (
        "Never have I ever scrolled back to our first texts just to laugh at how shy we were.",
        None,
        "simplify_long",
    ),
    "ag4_w05_rel_152": (
        "Never have I ever left something at someone's place just to see them again.",
        None,
        "simplify_long",
    ),
    "ag_b130_awk_04": (
        "Never have I ever gone for a hug while the other person tried to shake hands.",
        None,
        "simplify_long",
    ),
    "ag5_w05_com_161": (
        "Couples: shout how many pillows a bed needs on 3. Different answers? Argue it out!",
        None,
        "simplify_long",
    ),
    "ag5_w05_rel_180": (
        "{couple_1_player_1} & {couple_1_player_2}, then {couple_2_player_1} & {couple_2_player_2}: tell how you met, one word each!",
        None,
        "simplify_long",
    ),
    "ag_b130_rom_06": (
        "On 3, {couple_1_player_1} & {couple_1_player_2} and {couple_2_player_1} & {couple_2_player_2}: shout who says sorry first!",
        None,
        "simplify_long",
    ),
    "ag_s1c_028": (
        "20 seconds: {player_name} and {partner_name}, make up a cheesy Bollywood love scene, one line each!",
        None,
        "simplify_long",
    ),
    "ag_w2a7_010": (
        "15 seconds: {couple_1_player_1} & {couple_1_player_2} and {couple_2_player_1} & {couple_2_player_2}, name one sweet moment from this month!",
        None,
        "simplify_long",
    ),
    "ag_w2d7_005": (
        "20 seconds: {couple_1_player_1} & {couple_1_player_2} and {couple_2_player_1} & {couple_2_player_2}, copy your partner's funniest wedding dance move!",
        None,
        "simplify_long",
    ),
    "ag_b130_awk_05": (
        "Who is most likely to hold a door way too early and make someone awkwardly jog?",
        None,
        "simplify_long",
    ),
    "ag_w3e2_011": (
        "Who is most likely to sell your own stuff back to you? Give their sales pitch!",
        None,
        "simplify_long",
    ),
    "ag_w3e1_005": (
        "Never have I ever pressed a toy button in a quiet store and waited through the whole song.",
        None,
        "simplify_long",
    ),
    "ag5_w06_mec_015": (
        "Group names a topic — give 5 wrong answers fast without pausing!",
        None,
        "simplify_long",
    ),
    "ag5_w06_rel_015": (
        "40 seconds: describe home dishes without naming what's inside. Most guessed wins!",
        None,
        "simplify_long",
    ),
    "ag5_w06_rel_029": (
        "{selected_subgroup}, pitch a dream birthday party for someone here in 3 lines. They pick the winner!",
        None,
        "simplify_long",
    ),
    "ag_b130_com_09": (
        "20 seconds: rename tonight's group like a Bollywood movie title! Loudest cheer wins.",
        None,
        "simplify_long",
    ),
    "ag_s1c_006": (
        "{player_name}, sell a totally useless gadget in 15 seconds — why would your grandma still buy two?",
        None,
        "simplify_long",
    ),
    "ag4_w01_mec_094": (
        "{player_name}, what tiny daily skill would you rank #1 in? Who here could beat you?",
        None,
        "simplify_long",
    ),
    "ag4_w02_soc_048": (
        "{player_name}, what one honest note would you stick on your mirror for next year?",
        None,
        "simplify_long",
    ),
    "ag5_w01_soc_034": (
        "{player_name}, which friend role do you always play — fixer, clown, or listener?",
        None,
        "simplify_long",
    ),
    "ag5_w01_thr_085": (
        "Who here would you call at 2 AM with zero questions asked, and why?",
        None,
        "simplify_long",
    ),
    "ag5_w06_rel_066": (
        "Your parents sit next to your best friend. Which story do you pray stays secret?",
        None,
        "simplify_long",
    ),
    "ag5_w06_rel_070": (
        "You get into the wrong car and start complaining about the music. What do you say, {player_name}?",
        None,
        "simplify_long",
    ),
    "ag_w3e1_072": (
        "What job would your friends sign you up for without even asking you first?",
        None,
        "simplify_long",
    ),
    "ag4_w02_thr_058": (
        "Who is most likely to text 'we need to talk' and then mute their phone for 3 hours?",
        None,
        "simplify_long",
    ),
    "ag_w2a3_039": (
        "Who is most likely to sign everyone up for a 5K run with zero practice?",
        None,
        "simplify_long",
    ),
    "ag_w2d3_057": (
        "Who is most likely to spot a shy friend across a loud room and rescue them?",
        None,
        "simplify_long",
    ),
    "ag_w2d3_060": (
        "Who is most likely to bring full pro sports gear to a casual weekend match?",
        None,
        "simplify_long",
    ),
    "ag_w3c1_034": (
        "Who is most likely to give wild directions like 'turn left at the yellow cow'?",
        None,
        "simplify_long",
    ),
    "ag4_w04_thr_052": (
        "Never have I ever turned on airplane mode right after sending a risky text.",
        None,
        "simplify_long",
    ),
    "ag5_w06_rel_062": (
        "Slow-mo dance-off! 15 seconds each — rivals copy your best move. Closer copy wins!",
        None,
        "simplify_long",
    ),
    "ag_w3e1_064": (
        "Make 3 sounds from one secret place. First person to guess the place wins!",
        None,
        "simplify_long",
    ),
    # --- BRITISH IDIOMS / AI FILLER / HARD WORDS ---
    "ag6_adult_w12a_00452": (
        "Who is most likely to walk boldly into a storage closet looking for the exit?",
        None,
        "replace_british_idiom",
    ),
    "ag6_adult_w5a_00379": (
        "What's a bigger emergency: empty snack box or a dead phone charger?",
        ["Empty snack box", "Dead charger"],
        "replace_british_idiom",
    ),
    "ag_w2a7_065": (
        "What best-friend tradition will you never drop, even when life gets busy?",
        None,
        "remove_filler",
    ),
    "ag6_rel_w5a_00564": (
        "Who really controls the AC remote at home, and how did they win?",
        None,
        "remove_filler",
    ),
    "ag6_adult_w8a_01026": (
        "{player_name}, pick anyone here and ask them one bold question!",
        None,
        "simplify_idiom",
    ),
    "ag_s1d_018": (
        "{player_name}, what's the weirdest thing on a first date you sat through just to see what happens?",
        None,
        "simplify_slang_and_length",
    ),
    "ag6_adult_w2a_00729": (
        "{player_name}, what would you write on an anniversary card if you were 100% honest?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w8a_00631": (
        "Who is most likely to give a serious answer to a joke question?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w10a_00316": (
        "Who is most likely to hold a grudge against someone who has no idea?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w6a_01074": (
        "Who is most likely to talk through a whole movie like a sports announcer?",
        None,
        "simplify_hard_word",
    ),
    "ag5_w01_com_128": (
        "Never have I ever kept someone's food box so long that it basically became mine.",
        None,
        "simplify_hard_word",
    ),
    "ag5_w02_mec_157": (
        "Never have I ever read a menu two days before a date just to look cool.",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w13a_00549": (
        "Never have I ever asked 'why?' about a family rule and started a loud debate.",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w13a_00491": (
        "Never have I ever broken a best-friend promise over something super silly.",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_i5_00226": (
        "Never have I ever planned a smooth line and said something super weird instead.",
        None,
        "simplify_hard_word",
    ),
    "ag6_rel_w3a_01019": (
        "Who is most likely to say 'whatever you want' and then say no to every idea?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w9a_00763": (
        "Who is most likely to turn a tiny dare into a full movie scene?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w3a_01015": (
        "Who is most likely to say something totally normal that sounds super flirty?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w8a_00820": (
        "Who is most likely to think their flirting is hidden when everyone can see it?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w12a_00591": (
        "Who is most likely to get stuck halfway up a wall and try to make a deal with it?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w7a_00085": (
        "{player_name}, who here would you send to talk to aliens, hoping they keep them?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_fin1_00358": (
        "{player_name}, what tiny thing are you weirdly proud of that nobody else cares about?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w4a_00818": (
        "{player_name}, when did you act like an expert after just one week of a hobby?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w8a_00900": (
        "{player_name}, when did you find out you weren't as sneaky as you thought?",
        None,
        "simplify_hard_word",
    ),
    "ag6_rel_i5_00113": (
        "{player_name}, what did your family ask about {partner_name} that made you super shy?",
        None,
        "simplify_hard_word",
    ),
    "ag6_rel_w1a_00091": (
        "{player_name}, would {partner_name} call your flirting sneaky or totally obvious?",
        None,
        "simplify_hard_word",
    ),
    "ag6_rel_w5a_01161": (
        "{player_name}, who between you two blushes faster? Prove it right now!",
        None,
        "simplify_hard_word",
    ),
    "ag6_rel_w6a_00132": (
        "Which sweet romantic move failed so badly you both still cringe?",
        None,
        "simplify_hard_word",
    ),
    "ag6_rel_w8a_01136": (
        "{player_name}, what cute thing about {partner_name} do they not appreciate enough?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_top1_00032": (
        "Who is most likely to describe their job so weirdly that family thinks they're a spy?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w10a_00371": (
        "Who is most likely to brag after buying the better gift for their partner?",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w5a_01039": (
        "My proudest 'I was right' moment was proving that ___",
        None,
        "simplify_hard_word",
    ),
    "ag6_adult_w10a_00745": (
        "Name 3 things a cocky winner says!",
        None,
        "simplify_hard_word",
    ),
    "ag4_w05_mec_103": (
        "{player_name}, name 3 small hints that it's time for dinner guests to go home!",
        None,
        "simplify_hard_word",
    ),
    "ag_s1c_059": (
        "{player_name}, name 3 weird habits {partner_name} had early on that you now love!",
        None,
        "simplify_hard_word",
    ),
    "ag_w3a5_037": (
        "{player_name}, name 3 bold texts people send after ignoring you for weeks!",
        None,
        "simplify_hard_word",
    ),
    "ag_w3b5_053": (
        "{player_name}, name 3 bold lies people text when they haven't even left home!",
        None,
        "simplify_hard_word",
    ),
    "ag4_w01_thr_177": (
        "{player_name}, what tiny memory from meeting {target_name} do you both remember differently?",
        None,
        "simplify_hard_word",
    ),
    "ag4_w02_com_189": (
        "What cute habit of {partner_name} used to make you smile, but now drives you crazy?",
        None,
        "simplify_hard_word",
    ),
    "ag4_w03_soc_169": (
        "{player_name}, share one quiet compliment from {partner_name} you still remember.",
        None,
        "simplify_hard_word",
    ),
    "ag5_w05_soc_169": (
        "{player_name}, what small sign tells {partner_name} you need a hug right away?",
        None,
        "simplify_hard_word",
    ),
}

# Context-safe single-word simplifications for remaining ESL hard words.
SAFE_SWAPS: dict[str, str] = {
    "tragic": "sad",
    "bizarre": "weird",
    "shameless": "bold",
    "subtle": "small",
    "smug": "proud",
    "heirloom": "family item",
    "absurd": "crazy",
    "coincidence": "lucky chance",
    "ruthless": "mean",
    "candlelit": "candle",
    "tantrum": "cry-fit",
    "uproar": "big fuss",
    "truce": "peace deal",
    "vague": "unclear",
    "vaguely": "kind of",
    "sophisticated": "fancy",
    "incompatible": "bad match",
    "trivial": "tiny",
    "effortless": "easy",
    "enthusiastic": "excited",
    "hilarious": "super funny",
    "flustered": "shy",
    "wince": "cringe",
    "quirky": "cute and weird",
    "interrogate": "question hard",
    "sidekick": "buddy",
    "forfeit": "dare",
    "veto": "say no to",
    "candid": "real",
    "irrationally": "randomly",
    "brutally": "super",
}


def preserve_case(src: str, dst: str) -> str:
    if not src or not dst:
        return dst
    if src[0].isupper():
        return dst[0].upper() + dst[1:]
    return dst


def apply_safe_swaps(text: str) -> str:
    tokens: list[str] = []

    def mask(m: re.Match[str]) -> str:
        tokens.append(m.group(0))
        return f"\x00PH{len(tokens)-1}\x00"

    out = re.sub(r"\{[a-zA-Z0-9_]+\}", mask, text)
    pat = re.compile(r"\b(" + "|".join(sorted(map(re.escape, SAFE_SWAPS), key=len, reverse=True)) + r")\b", re.I)
    out = pat.sub(lambda m: preserve_case(m.group(0), SAFE_SWAPS[m.group(0).lower()]), out)
    out = re.sub(r"\bTiebreaker:", "Bonus round:", out)
    out = re.sub(r"\btie-breaker\b", "bonus round", out, flags=re.I)
    out = re.sub(r"\s{2,}", " ", out)
    # Fix simple a/an
    out = re.sub(
        r"\b(a|an|A|An)\s+([A-Za-z]{2,})",
        lambda m: (
            m.group(0)
            if m.group(2).lower().startswith(("uni", "use", "eu", "one", "hour", "honest", "heir"))
            else (("An " if m.group(1)[0].isupper() else "an ") + m.group(2))
            if m.group(1).lower() == "a" and m.group(2)[0].lower() in "aeiou"
            else (("A " if m.group(1)[0].isupper() else "a ") + m.group(2))
            if m.group(1).lower() == "an" and m.group(2)[0].lower() not in "aeiou"
            else m.group(0)
        ),
        out,
    )
    for i, ph in enumerate(tokens):
        out = out.replace(f"\x00PH{i}\x00", ph)
    return out.strip()


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9{} ]+", "", text.lower())).strip()


def main() -> None:
    con = sqlite3.connect(STAGING_DB)
    cur = con.cursor()
    cur.execute(
        """
        SELECT t.id, t.canonical_key, t.game_id, t.maturity_bucket, t.content_pack,
               l.id, l.prompt_text, l.options_localized
        FROM content_questiontemplate t
        JOIN content_questionlocalization l ON l.template_id = t.id AND l.locale = 'en' AND l.is_archived = 0
        WHERE t.review_status = 'approved'
        """
    )
    rows = cur.fetchall()
    existing_norms = {norm(r[6]): r[1] for r in rows}

    changes = []
    reason_counts = collections.Counter()
    skipped_dup = 0

    for tid, key, game, bucket, pack, loc_id, text, raw_opts in rows:
        opts = json.loads(raw_opts or "[]")
        if key in MANUAL_REWRITES:
            new_text, new_opts, reason = MANUAL_REWRITES[key]
            new_opts = new_opts if new_opts is not None else opts
        else:
            new_text = apply_safe_swaps(text)
            new_opts = [apply_safe_swaps(str(o)) for o in opts]
            reason = "auto_esl_simplify"

        if sorted(re.findall(r"\{[a-zA-Z0-9_]+\}", text)) != sorted(re.findall(r"\{[a-zA-Z0-9_]+\}", new_text)):
            continue
        if new_text == text and new_opts == opts:
            continue

        old_n, new_n = norm(text), norm(new_text)
        if new_n != old_n and new_n in existing_norms and existing_norms[new_n] != key:
            skipped_dup += 1
            continue

        existing_norms.pop(old_n, None)
        existing_norms[new_n] = key
        cur.execute(
            "UPDATE content_questionlocalization SET prompt_text = ?, options_localized = ? WHERE id = ?",
            (new_text, json.dumps(new_opts, ensure_ascii=False), loc_id),
        )
        reason_counts[reason] += 1
        changes.append(
            {
                "key": key,
                "game": game,
                "bucket": bucket,
                "reason": reason,
                "before": text,
                "after": new_text,
            }
        )

    con.commit()
    con.close()

    with CHANGELOG_PATH.open("w", encoding="utf-8") as fh:
        for ch in changes:
            fh.write(json.dumps(ch, ensure_ascii=False) + "\n")

    print(f"Applied {len(changes)} verified editorial edits to staging.sqlite3 (skipped_dup={skipped_dup})")
    print("By reason:", dict(reason_counts))


if __name__ == "__main__":
    main()
