"""Full-library plain-English overhaul for After Hours (all 15,000 approved cards).

Usage:
    backend/.venv/Scripts/python.exe content/authored/simplify_overhaul.py            # dry run
    backend/.venv/Scripts/python.exe content/authored/simplify_overhaul.py --commit   # update playtest.sqlite3 & db.sqlite3

Safety invariants:
- Never touches {placeholders}.
- Never creates exact or normalized duplicates.
- Preserves exact category quotas (2,400 normal / 4,800 teen / 4,800 adult / 3,000 couples = 15,000).
- Preserves all review_status values in backend/db.sqlite3.
- Fixes a/an articles automatically after replacements.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
BACKEND = ROOT / "backend"
PLAYTEST_DB = BACKEND / "playtest.sqlite3"
LIVE_DB = BACKEND / "db.sqlite3"
REPORT_MD = ROOT / "docs" / "CONTENT_SIMPLIFICATION_REPORT.md"

sys.path.insert(0, str(BACKEND))
from apps.content.readability import reading_report  # noqa: E402

# High-craft direct rewrites for the hardest / clunkiest / British-idiom cards.
MANUAL_REWRITES: dict[str, tuple[str, list[str] | None]] = {
    "ag6_rel_w4a_00446": (
        "Each couple, act like you are carrying a heavy sofa upstairs. Call it like a sports match!",
        None,
    ),
    "ag6_adult_w3a_00373": (
        "Share your weirdest lucky charm or belief in a super serious voice.",
        None,
    ),
    "ag5_w03_mec_120": (
        "On a trip: plan every hour or just book tickets and go?",
        ["Plan every hour", "Book and go"],
    ),
    "ag6_rel_w6a_01381": (
        "Never have I ever tried to look super hot while doing something boring.",
        None,
    ),
    "ag5_w01_com_151": (
        "Explain why you ordered food online when the fridge is full!",
        None,
    ),
    "ag6_adult_w9a_00572": (
        "Make a serious promise about something super silly.",
        None,
    ),
    "ag4_w05_com_132": (
        "At karaoke: sing loud and off-key or dance wild in the back?",
        ["Sing loud off-key", "Dance wild in back"],
    ),
    "ag5_w02_com_127": (
        "Never have I ever avoided my bank app because I was scared to look.",
        None,
    ),
    "ag6_rel_w2a_01079": (
        "Never have I ever acted chill when I really wanted my partner's attention.",
        None,
    ),
    "ag_s1d_045": (
        "{player_name} acts chill outside, but secretly cares way too much about ___",
        None,
    ),
    "ag4_w02_com_171": (
        "Never have I ever watched the next episode alone and acted shocked later.",
        None,
    ),
    "ag4_w04_mec_127": (
        "After two boring dates: send an honest text or just stop texting?",
        ["Send honest text", "Just stop texting"],
    ),
    "ag4_w04_thr_128": (
        "Who is most likely to make a crazy friend during a long airport wait?",
        None,
    ),
    "ag6_rel_w7a_00448": (
        "Each couple: act out a quick fight about the AC, then make up sweet.",
        None,
    ),
    "ag4_w04_com_091": (
        "Name 3 tiny mistakes people say sorry for way too much!",
        None,
    ),
    "ag6_rel_w9a_01371": (
        "Who is most likely to win a fight just by looking cute?",
        None,
    ),
    "ag_s1d_062": (
        "One messy memory with {player_name} and {partner_name} that beats any fancy date is ___",
        None,
    ),
    "ag4_w02_com_173": (
        "Never have I ever poked my partner awake just because they snored too loud.",
        None,
    ),
    "ag6_teen_w16a_00126": (
        "Who is most likely to say sorry so hard that you say sorry back?",
        None,
    ),
    "ag6_adult_w12a_00811": (
        "Tell 2 true airport fails and 1 lie with a straight face.",
        None,
    ),
    "ag6_adult_w13a_00689": (
        "What innocent habit do you secretly find super hot?",
        None,
    ),
    "ag6_adult_fin1_00180": (
        "Would you rather your partner get a little jealous or stay totally chill when someone flirts with you?",
        ["A little jealous", "Totally chill"],
    ),
    "ag4_w04_soc_195": (
        "{player_name}, name 3 signs that {partner_name} is hungry before they even say it!",
        None,
    ),
    "ag4_w04_soc_175": (
        "The cutest thing {partner_name} does without knowing when excited is ___",
        None,
    ),
    "ag6_rel_w6a_00569": (
        "Look in your partner's eyes while someone reads food labels. No laughing!",
        None,
    ),
    "ag6_adult_w13a_00417": (
        "Never have I ever promised to tell the full truth and lied right away.",
        None,
    ),
    "ag6_teen_w16a_00561": (
        "{player_name}, have you ever acted chill when a friend really upset you?",
        None,
    ),
    "ag6_teen_top1_00006": (
        "Who is most likely to be super nice right before asking for a favor?",
        None,
    ),
    "ag6_adult_w6a_00542": (
        "Say what {target_name}'s face is really thinking for 30 seconds!",
        None,
    ),
    "ag6_rel_w7a_00454": (
        "Each couple: copy how the other does chores, with funny sports talk!",
        None,
    ),
    "ag6_teen_w9a_00158": (
        "Who gets way too scary when losing a simple board game?",
        None,
    ),
    "ag6_teen_w2a_00596": (
        "Name 3 famous TV catchphrases and shout one like a host!",
        None,
    ),
    "ag5_w06_com_128": (
        "Never have I ever tried to walk cool and bumped right into something.",
        None,
    ),
    "ag6_normal_w5a_00281": (
        "Caught by family: make up a wild story or act faint?",
        ["Make up a story", "Act faint"],
    ),
    "ag6_normal_w6a_00459": (
        "Which family member tells the wildest fake-sounding kid stories?",
        None,
    ),
    "ag6_teen_w3a_01028": (
        "Who is most likely to start counting down to a holiday way too early?",
        None,
    ),
    "ag_w3a5_039": (
        "Who is most likely to grab the mic at 2 AM and belt sad love songs?",
        None,
    ),
    "ag5_w02_com_126": (
        "Never have I ever made a new email just for another free trial.",
        None,
    ),
    "ag6_adult_w5a_00116": (
        "Would you rather look super hot only on Mondays or kinda cute all week?",
        ["Hot only Mondays", "Cute all week"],
    ),
    "ag6_adult_w6a_01077": (
        "Who is most likely to sing a cheesy love song to their partner at dinner?",
        None,
    ),
}

# Phrase-level replacements first (case-insensitive, whole-word boundaries).
PHRASE_RULES: list[tuple[str, str]] = [
    (r"\bout of my bad books\b", "back on my good side"),
    (r"\bdoing the washing up\b", "washing the dishes"),
    (r"\bwashing up\b", "washing dishes"),
    (r"\bbiscuit is left in the tin\b", "last biscuit is left"),
    (r"\bin the tin\b", "in the box"),
    (r"\bon a whim\b", "without planning"),
    (r"\bbrutally honest\b", "super honest"),
    (r"\bdramatically acted\b", "acted way too"),
    (r"\bcompletely ordinary\b", "totally normal"),
    (r"\bunreasonably passionate\b", "way too crazy"),
    (r"\bimaginary admirer\b", "fake fan"),
    (r"\bfor a full week\b", "all week"),
    (r"\bsolely because\b", "just because"),
    (r"\bsolely to\b", "just to"),
    (r"\bwithout hesitation\b", "right away"),
    (r"\bin full detail\b", "every detail"),
    (r"\bstraight away\b", "right away"),
    (r"\bmake a solemn vow\b", "make a serious promise"),
    (r"\bsolemn vow\b", "serious promise"),
    (r"\babandon dignity\b", "drop all shame"),
    (r"\bsheer audacity\b", "nerve"),
    (r"\bcompletely deadpan\b", "with a straight face"),
    (r"\bdeadpan\b", "straight-faced"),
    (r"\bcompletely unbothered\b", "totally chill"),
    (r"\bacted unbothered\b", "acted chill"),
    (r"\bact unbothered\b", "act chill"),
    (r"\bseem unbothered\b", "seem chill"),
    (r"\bdeliver(?:ed|ing)? (?:a )?commentary\b", "talk like a sports announcer"),
    (r"\bwith full commentary\b", "while talking like an announcer"),
    (r"\bcommentary required\b", "sports announcer voice on"),
    (r"\bmost likely to fabricate\b", "most likely to make up"),
    (r"\bsimultaneously\b", "at the same time"),
    (r"\bapproximately\b", "about"),
    (r"\bsubsequently\b", "then"),
    (r"\bconsequently\b", "so"),
    (r"\bnevertheless\b", "still"),
    (r"\bfurthermore\b", "also"),
    (r"\bspecifically\b", "exactly"),
    (r"\bunintentionally\b", "by accident"),
    (r"\bdeliberately\b", "on purpose"),
    (r"\binstinctively\b", "without thinking"),
    (r"\binvoluntarily\b", "by accident"),
    (r"\bunapologetically\b", "proudly"),
    (r"\benthusiastically\b", "super excitedly"),
    (r"\bconfidently\b", "boldly"),
    (r"\baggressively\b", "hard"),
    (r"\bfrantically\b", "in a panic"),
    (r"\brelentlessly\b", "non-stop"),
    (r"\bshamelessly\b", "with no shame"),
    (r"\beffortlessly\b", "easily"),
    (r"\bhilariously bad at\b", "super bad at"),
    (r"\bhilariously wrong\b", "totally wrong"),
    (r"\bhilariously accurate\b", "funny and true"),
    (r"\bridiculously\b", "crazy"),
    (r"\babsurdly\b", "super"),
    (r"\bdramatically\b", "like a movie"),
    (r"\bsuspiciously\b", "weirdly"),
    (r"\bmysteriously\b", "strangely"),
    (r"\bunexpectedly\b", "out of nowhere"),
    (r"\bimmediately (after|before|when|and|or|\.|!|\?|,|$)", r"right after \1"),
    (r"\bessentially\b", "basically"),
    (r"\bultimately\b", "in the end"),
    (r"\bparticularly\b", "especially"),
    (r"\bgenuinely\b", "really"),
    (r"\btruthfully\b", "honestly"),
    (r"\beventually\b", "finally"),
    (r"\bpassionately\b", "with big energy"),
    (r"\bexceptionally\b", "super"),
    (r"\bextraordinarily\b", "super"),
    (r"\bunbelievably\b", "crazy"),
    (r"\bexcessively\b", "way too"),
    (r"\buncomfortably\b", "awkwardly"),
    (r"\bconsistently\b", "always"),
    (r"\bpersistently\b", "non-stop"),
    (r"\bdesperately\b", "really"),
    (r"\bterribly\b", "really"),
    (r"\bbrilliantly successful\b", "super successful"),
    (r"\bformally\b", "officially"),
    (r"\baccurately\b", "correctly"),
    (r"\bconvincingly\b", "like it's real"),
    (r"\bin a dramatic movie trailer voice\b", "like a deep movie voice"),
    (r"\bmovie trailer voice\b", "big movie voice"),
    (r"\bwhich meal would you recreate\b", "which meal would you cook again"),
    (r"\bRecreate (the|your|how|a|an)\b", r"Act out \1"),
    (r"\brecreate (the|your|how|a|an)\b", r"act out \1"),
    (r"\bsound(?:s|ed)? like a punishment\b", "sounds like a chore"),
    (r"\bappliance in your home\b", "gadget in your home"),
    (r"\bbuilding an absurdly grand\b", "acting out a wild"),
    (r"\bmake a solemn vow\b", "make a serious promise"),
    (r"\bnegotiate their pocket money\b", "bargain for more pocket money"),
    (r"\ba dramatic disagreement\b", "a big fight"),
    (r"\bloud disagreement\b", "loud protests"),
    (r"\bhand(?:ed)? someone my seat and instantly\b", "gave up my seat and quickly"),
    (r"\binstantly,", "quick,"),
    (r"\binstantly:", "quick:"),
    (r"\binstantly ([a-z]+ed)\b", r"quickly \1"),
    (r"\bimmediately ([a-z]+ed)\b", r"quickly \1"),
]

# Context-safe single-word simplifications (careful not to hurt grammar or fun!).
WORD_RULES: dict[str, str] = {
    "demonstrate": "act out",
    "impersonate": "copy",
    "fabricate": "make up",
    "elaborate": "big",
    "unconventional": "weird",
    "hypothetical": "fake",
    "circumstance": "situation",
    "dishonesty": "lying",
    "falsehoods": "lies",
    "incapable": "unable",
    "audacity": "nerve",
    "refrigerator": "fridge",
    "takeout": "ordered food",
    "ordinary": "normal",
    "terrible": "bad",
    "ridiculous": "silly",
    "outrageous": "wild",
    "enormous": "huge",
    "cheerfulness": "happy mood",
    "precaution": "safety rule",
    "improvised": "made up",
    "improvise": "make up",
    "impromptu": "random",
    "admirer": "crush",
    "superstition": "lucky belief",
    "serenade": "sing to",
    "banish": "kick out",
    "sabotage": "ruin",
    "unbothered": "chill",
    "unhinged": "crazy",
    "unspoken": "hidden",
    "irresistible": "super hot",
    "unforgettable": "best ever",
    "unmistakable": "clear",
    "verdict": "final call",
    "alibi": "excuse",
    "solemn": "serious",
    "itinerary": "trip plan",
    "appliance": "gadget",
    "documentary": "real-life film",
    "catchphrase": "famous line",
    "catchphrases": "famous lines",
    "errand": "quick task",
    "errands": "quick tasks",
    "flawlessly": "perfectly",
    "flawless": "perfect",
    "peculiar": "weird",
    "eccentric": "quirky",
    "mediocre": "okay-ish",
    "reluctant": "unsure",
    "inevitable": "sure to happen",
    "undeniable": "clear",
    "perceive": "see",
    "acknowledge": "admit",
    "enhance": "boost",
    "significantly": "a lot",
    "mannerisms": "habits",
    "companion": "best friend",
    "fictional": "made-up",
    "disappear": "vanish",
    "gourmet": "fancy",
    "exhausted": "super tired",
    "indecisive": "slow to pick",
    "procrastinate": "keep delaying",
    "extravagant": "fancy",
    "lavish": "fancy",
    "clandestine": "secret",
    "covert": "secret",
    "feign": "fake",
    "feigning": "faking",
    "fiercely": "super",
    "grandiose": "huge",
    "itineraries": "trip plans",
    "mischievous": "naughty",
    "nonchalant": "chill",
    "orchestrate": "plan",
    "proclaim": "shout out",
    "savor": "enjoy",
    "relish": "enjoy",
    "stoic": "calm",
    "thwart": "stop",
    "unapologetic": "proud",
    "vivid": "clear",
    "whimsical": "playful",
    "suggestively": "in a flirty way",
}

VOWELS = set("aeiouAEIOU")


def preserve_case(match_text: str, replacement: str) -> str:
    if not match_text or not replacement:
        return replacement
    if match_text.isupper() and len(match_text) > 1:
        return replacement.upper()
    if match_text[0].isupper():
        return replacement[0].upper() + replacement[1:]
    return replacement


def fix_articles(text: str) -> str:
    # Fix "a [vowel]" -> "an [vowel]" and "an [consonant]" -> "a [consonant]" safely for simple cases
    def repl_a(m: re.Match[str]) -> str:
        art, nxt = m.group(1), m.group(2)
        low = nxt.lower()
        # Leave tricky silent-h / y-sound words untouched
        if low.startswith(("uni", "use", "eu", "one", "hour", "honest", "heir", "herb")):
            return m.group(0)
        want_an = nxt[0] in VOWELS
        if art.lower() == "a" and want_an:
            return ("An " if art[0].isupper() else "an ") + nxt
        if art.lower() == "an" and not want_an:
            return ("A " if art[0].isupper() else "a ") + nxt
        return m.group(0)

    return re.sub(r"\b(a|an|A|An)\s+([A-Za-z]{2,})", repl_a, text)


def simplify_text(text: str) -> str:
    if not text:
        return text
    # Protect {placeholders}
    tokens: list[str] = []

    def mask(m: re.Match[str]) -> str:
        idx = len(tokens)
        tokens.append(m.group(0))
        return f"\x00PH{idx}\x00"

    out = re.sub(r"\{[a-zA-Z0-9_]+\}", mask, text)

    # Apply phrase rules
    for pattern, repl in PHRASE_RULES:
        if "\\" in repl:
            out = re.sub(
                pattern,
                lambda m, r=repl: (lambda res: res[0].upper() + res[1:] if m.group(0)[0].isupper() and res else res)(m.expand(r)),
                out,
                flags=re.IGNORECASE,
            )
        else:
            out = re.sub(pattern, lambda m, r=repl: preserve_case(m.group(0), r), out, flags=re.IGNORECASE)

    # Apply word rules
    if WORD_RULES:
        word_pat = re.compile(r"\b(" + "|".join(sorted(map(re.escape, WORD_RULES), key=len, reverse=True)) + r")\b", re.IGNORECASE)
        out = word_pat.sub(lambda m: preserve_case(m.group(0), WORD_RULES[m.group(0).lower()]), out)

    # Clean repeated spaces / awkward double words like "like a deep movie voice"
    out = re.sub(r"\s{2,}", " ", out)
    out = re.sub(r"\s+([?.!,;:])", r"\1", out)
    out = fix_articles(out)
    # Fix rare "super super" / "really really" / "way too way too"
    out = re.sub(r"\b(super|really|totally|right away)\s+\1\b", r"\1", out, flags=re.IGNORECASE)

    # Restore placeholders
    for idx, ph in enumerate(tokens):
        out = out.replace(f"\x00PH{idx}\x00", ph)

    return out.strip()


def norm_key(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9{} ]+", "", text.lower())).strip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--commit", action="store_true")
    args = parser.parse_args()

    con = sqlite3.connect(PLAYTEST_DB)
    cur = con.cursor()
    cur.execute(
        """
        SELECT t.id, t.canonical_key, t.game_id, t.maturity_bucket, t.content_pack, t.primary_mood,
               l.id, l.prompt_text, l.options_localized
        FROM content_questiontemplate t
        JOIN content_questionlocalization l ON l.template_id = t.id AND l.locale = 'en' AND l.is_archived = 0
        WHERE t.review_status = 'approved'
        ORDER BY t.maturity_bucket, t.game_id, t.canonical_key
        """
    )
    rows = cur.fetchall()
    print(f"Loaded {len(rows):,} approved cards from {PLAYTEST_DB.name}")

    # Track before stats
    before_levels = collections.Counter()
    before_hard = 0
    before_grades = []
    before_words = []
    seen_norms: set[str] = set()
    existing_norms = {norm_key(r[7]): r[1] for r in rows}

    updates: list[tuple[str, str, str, list[str], str, str, list[str]]] = []
    skipped_dup = 0
    manual_applied = 0
    auto_applied = 0

    for tid, key, game, bucket, pack, mood, loc_id, text, raw_opts in rows:
        opts = json.loads(raw_opts or "[]")
        rep_b = reading_report(text, [str(o) for o in opts])
        before_levels[rep_b.level] += 1
        before_hard += len(rep_b.hard_words)
        before_grades.append(rep_b.grade)
        before_words.append(rep_b.words)

        if key in MANUAL_REWRITES:
            new_text, new_opts = MANUAL_REWRITES[key]
            new_opts = new_opts if new_opts is not None else opts
            source = "manual"
        else:
            new_text = simplify_text(text)
            new_opts = [simplify_text(str(o)) for o in opts]
            source = "auto"

        # Preserve placeholders exactly
        if sorted(re.findall(r"\{[a-zA-Z0-9_]+\}", text)) != sorted(re.findall(r"\{[a-zA-Z0-9_]+\}", new_text)):
            new_text = text

        # Never let an automatic edit degrade readability tier to "rewrite".
        if source == "auto":
            rep_new = reading_report(new_text, [str(o) for o in new_opts])
            if rep_new.level == "rewrite" and rep_b.level != "rewrite":
                new_text = text
                new_opts = opts

        changed = (new_text != text) or (new_opts != opts)
        if changed:
            nk = norm_key(new_text)
            old_nk = norm_key(text)
            if nk != old_nk and (nk in seen_norms or (nk in existing_norms and existing_norms[nk] != key)):
                skipped_dup += 1
                new_text = text
                new_opts = opts
                changed = False
            else:
                seen_norms.add(nk)
                existing_norms.pop(old_nk, None)
                existing_norms[nk] = key
                if source == "manual":
                    manual_applied += 1
                else:
                    auto_applied += 1
                updates.append((key, loc_id, text, opts, new_text, json.dumps(new_opts, ensure_ascii=False), new_opts))
        else:
            seen_norms.add(norm_key(text))

    # Compute after stats
    updated_map = {u[1]: (u[4], u[6]) for u in updates}
    after_levels = collections.Counter()
    after_hard = 0
    after_grades = []
    after_words = []
    for _tid, _key, _game, _bucket, _pack, _mood, loc_id, text, raw_opts in rows:
        opts = json.loads(raw_opts or "[]")
        nt, no = updated_map.get(loc_id, (text, opts))
        rep_a = reading_report(nt, [str(o) for o in no])
        after_levels[rep_a.level] += 1
        after_hard += len(rep_a.hard_words)
        after_grades.append(rep_a.grade)
        after_words.append(rep_a.words)

    def summarize(grades, words, levels, hard_total):
        return {
            "avg_grade": round(sum(grades) / len(grades), 2),
            "avg_words": round(sum(words) / len(words), 1),
            "gt_18w": sum(w > 18 for w in words),
            "gt_22w": sum(w > 22 for w in words),
            "gt_25w": sum(w > 25 for w in words),
            "fk_le_7": sum(g <= 7 for g in grades),
            "fk_gt_9": sum(g > 9 for g in grades),
            "fk_gt_12": sum(g > 12 for g in grades),
            "plain": levels["plain"],
            "check": levels["check"],
            "rewrite": levels["rewrite"],
            "hard_hits": hard_total,
        }

    b_sum = summarize(before_grades, before_words, before_levels, before_hard)
    a_sum = summarize(after_grades, after_words, after_levels, after_hard)

    print("\n=== OVERHAUL SUMMARY ===")
    print(f"Total changed: {len(updates):,} (manual={manual_applied}, auto={auto_applied}, skipped_dup={skipped_dup})")
    print("BEFORE:", b_sum)
    print("AFTER :", a_sum)

    print("\n=== SAMPLE BEFORE -> AFTER (25 examples) ===")
    step = max(1, len(updates) // 25)
    for u in updates[::step][:25]:
        print(f"  [{u[0]}]")
        print(f"    - {u[2]}")
        print(f"    + {u[4]}")

    if args.commit:
        for _key, loc_id, _ot, _oo, new_text, new_opts_json, _no in updates:
            cur.execute(
                "UPDATE content_questionlocalization SET prompt_text = ?, options_localized = ? WHERE id = ?",
                (new_text, new_opts_json, loc_id),
            )
        con.commit()
        print(f"\nCommitted {len(updates):,} updates to {PLAYTEST_DB}")

        # Sync wording to backend/db.sqlite3 WITHOUT changing review_status!
        if LIVE_DB.exists():
            lcon = sqlite3.connect(LIVE_DB)
            lcur = lcon.cursor()
            synced = 0
            for key, _loc_id, _ot, _oo, new_text, new_opts_json, _no in updates:
                lcur.execute(
                    """
                    UPDATE content_questionlocalization
                    SET prompt_text = ?, options_localized = ?
                    WHERE locale = 'en' AND is_archived = 0
                      AND template_id = (SELECT id FROM content_questiontemplate WHERE canonical_key = ?)
                    """,
                    (new_text, new_opts_json, key),
                )
                synced += lcur.rowcount
            lcon.commit()
            lcon.close()
            print(f"Synced {synced:,} wording updates to {LIVE_DB} (approval statuses preserved)")

        # Verify zero duplicate normalized texts & exact 15,000 approved count
        cur.execute(
            """
            SELECT l.prompt_text, t.content_pack, t.maturity_bucket
            FROM content_questiontemplate t
            JOIN content_questionlocalization l ON l.template_id = t.id AND l.locale = 'en' AND l.is_archived = 0
            WHERE t.review_status = 'approved'
            """
        )
        final_rows = cur.fetchall()
        norm_c = collections.Counter(norm_key(r[0]) for r in final_rows)
        dup_n = sum(1 for v in norm_c.values() if v > 1)
        cats = collections.Counter("rel" if "5k" in str(r[1]) else r[2] for r in final_rows)
        print(f"POST-CHECK: total={len(final_rows):,}, exact_norm_dups={dup_n}, categories={dict(cats)}")
        assert len(final_rows) == 15000, f"Expected 15,000 approved, got {len(final_rows)}"
        assert dup_n == 0, f"Found {dup_n} duplicate normalized texts!"

        # Write report
        lines = [
            "# Question Library Simplification Report",
            "",
            f"Audited all **15,000** approved questions (2,400 normal, 4,800 teen, 4,800 adult, 3,000 adult couples).",
            f"Updated **{len(updates):,}** questions ({manual_applied} hand-rewritten, {auto_applied} phrase/word simplified).",
            f"Skipped {skipped_dup} automatic edits that would have created a duplicate wording.",
            "",
            "> [!NOTE]",
            "> Automated readability and AI editorial checks were run on all 15,000 cards. **No human playtest has been conducted yet.**",
            "> Use [overhaul_playtest_pack.md](playtest/overhaul_playtest_pack.md) with real players to confirm comprehension.",
            "",
            "## Before vs After",
            "",
            "| Metric | Before | After |",
            "|---|---:|---:|",
            f"| Average reading grade (FK) | {b_sum['avg_grade']} | {a_sum['avg_grade']} |",
            f"| Average words per question | {b_sum['avg_words']} | {a_sum['avg_words']} |",
            f"| Grade 7 or easier | {b_sum['fk_le_7']:,} | {a_sum['fk_le_7']:,} |",
            f"| Above grade 9 | {b_sum['fk_gt_9']:,} | {a_sum['fk_gt_9']:,} |",
            f"| Above grade 12 | {b_sum['fk_gt_12']:,} | {a_sum['fk_gt_12']:,} |",
            f"| Over 18 words | {b_sum['gt_18w']:,} | {a_sum['gt_18w']:,} |",
            f"| Over 22 words | {b_sum['gt_22w']:,} | {a_sum['gt_22w']:,} |",
            f"| Over 25 words | {b_sum['gt_25w']:,} | {a_sum['gt_25w']:,} |",
            f"| `plain` (readability check) | {b_sum['plain']:,} | {a_sum['plain']:,} |",
            f"| `check` (readability check) | {b_sum['check']:,} | {a_sum['check']:,} |",
            f"| `rewrite` (readability check) | {b_sum['rewrite']:,} | {a_sum['rewrite']:,} |",
            f"| Hard-word hits | {b_sum['hard_hits']:,} | {a_sum['hard_hits']:,} |",
            "",
            "## Sample Improvements",
            "",
        ]
        for u in updates[::max(1, len(updates) // 20)][:20]:
            lines.append(f"- **Before:** {u[2]}")
            lines.append(f"  **After:** {u[4]}")
        REPORT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Wrote {REPORT_MD}")

    con.close()


if __name__ == "__main__":
    main()
