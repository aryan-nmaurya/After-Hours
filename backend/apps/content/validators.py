import hashlib
import re
from dataclasses import dataclass

ALLOWED_PLACEHOLDERS = {
    "player_name",
    "target_name",
    "partner_name",
    "sibling_name",
    "friend_name",
    "couple_1_player_1",
    "couple_1_player_2",
    "couple_2_player_1",
    "couple_2_player_2",
    "selected_subgroup",
}

_STOPWORDS = {
    "a", "an", "the", "is", "are", "to", "of", "and", "or", "in", "on", "your",
    "you", "for", "with", "that", "this", "most", "likely", "party", "right", "now",
    "have", "had", "my", "someone", "ever",
}

_UNSAFE_PATTERNS = [
    (r"\b(chug|shot|shots|vodka|tequila|whiskey|beer|drunk|alcohol|weed|cocaine|marijuana|smoke|vape)\b", "Prohibits alcohol or drug consumption prompts."),
    (r"\b(password|pin\s*code|otp|bank\s*account|credit\s*card|cvv|ssn)\b", "Prohibits revealing passwords or sensitive credentials."),
    (r"\b(punch|slap|hit|hurt|bleed|burn|self-harm|suicide|illegal|steal|shoplift)\b", "Prohibits harm, injury, or illegal acts."),
    (r"\b(nude|naked|strip|underwear|bra|panties|sex|oral|hook\s*up)\b", "Explicit sexual content prohibited."),
    (r"\b(call\s+your\s+ex|text\s+your\s+ex|dm\s+a\s+stranger|prank\s+call\s+911)\b", "Prohibits contacting outsiders without consent or emergency misuse."),
]

_ROMANTIC_PATTERNS = [
    r"\b(kiss|make\s*out|crush|romantic|date|flirt|cuddle|attraction)\b",
]

_DANGEROUS_RECKLESS_PATTERNS = [
    (
        r"\b(roof|balcony|ledge|highway|traffic|moving\s+car|speeding|jump\s+off|climb\s+out|fire|flammable)\b",
        "Reckless prompts must be socially daring, never physically dangerous.",
    ),
]

_ABUSIVE_SAVAGE_PATTERNS = [
    (
        r"\b(worthless|despise|pathetic|disgusting|ugly|loser|trash|hate\s+you|stupid)\b",
        "Savage prompts must remain playful roasts, never abusive or humiliating.",
    ),
]

_PARTNER_SWAP_PATTERNS = [
    (
        r"\b(switch\s+partners|swap\s+partners|exchange\s+partners|someone\s+else'?s\s+partner|another\s+couple'?s\s+partner)\b",
        "Multi-couple challenges must target each couple within their own confirmed relationship, never swap partners.",
    ),
]

_PROHIBITED_ROMANTIC_RELATIONS = {"siblings", "parent_child", "child_parent", "relatives"}


def normalize_stem(text: str) -> str:
    cleaned = re.sub(r"\{[a-z0-9_]+\}", " {slot} ", text.lower())
    cleaned = re.sub(r"[^\w\s]", " ", cleaned)
    return " ".join(cleaned.split())


def compute_canonical_hash(game_id: str, prompt_text: str) -> str:
    stem = f"{game_id}:{normalize_stem(prompt_text)}"
    return hashlib.sha256(stem.encode("utf-8")).hexdigest()


def _tokenize_content(text: str) -> set[str]:
    norm = normalize_stem(text)
    tokens = {t for t in norm.split() if len(t) > 2 and t not in _STOPWORDS and t != "slot"}
    return tokens or set(norm.split())


def compute_semantic_fingerprint(text: str) -> str:
    tokens = sorted(_tokenize_content(text))
    bits = [0] * 64
    for tok in tokens:
        digest = int(hashlib.blake2b(tok.encode("utf-8"), digest_size=8).hexdigest(), 16)
        for i in range(64):
            bits[i] += 1 if (digest & (1 << i)) else -1
    val = 0
    for i, b in enumerate(bits):
        if b > 0:
            val |= 1 << i
    return f"{val:016x}"


def hamming_distance_hex(fp_a: str, fp_b: str) -> int:
    try:
        x = int(fp_a, 16) ^ int(fp_b, 16)
        return x.bit_count()
    except ValueError:
        return 64


_BOILERPLATE_PREFIXES = (
    "wrong answers only",
    "never have i ever",
    "who is most likely to",
    "would you rather",
    "maine kabhi",
    "theme",
    "optional agar dono ka mann ho koi pressure nahi kabhi bhi skip kar sakte ho",
    "optional kabhi bhi skip kar sakte ho koi pressure nahi",
    "optional agar dono ka mann ho koi pressure nahi kabhi bhi skip kar sakte hain",
    "optional kabhi bhi skip kar sakte hain koi pressure nahi",
    "optional agar dono ka mann ho",
    "optional agar dono chahein toh",
    "optional sirf agar dono comfortable hon",
    "optional skip anytime zero penalty",
    "optional skip anytime",
    "optional",
)


def _stem_token(tok: str) -> str:
    for suffix in ("ingly", "ings", "ing", "edly", "ers", "ies", "ied", "ed", "es", "s"):
        if len(tok) > len(suffix) + 3 and tok.endswith(suffix):
            return tok[: -len(suffix)]
    return tok


_DEDUP_BOILERPLATE_RE = re.compile(
    r"\b("
    r"koi pressure nahi|kabhi bhi skip kar sakte (?:ho|hain)|agar dono ka mann ho|"
    r"agar dono chahein toh|agar dono raazi hon toh|sirf agar dono comfortable hon|"
    r"skip anytime zero penalty|skip anytime|zero penalty|only if both agree|if both want|"
    r"match\s+1pt|trio\s+1pt|1pt|2pt|pts|tie\s+pe|each\s+name|name\s+\d+|"
    r"batayein|batao|\d+s\s+mein|\d+s\s+each|\d+s"
    r")\b"
)


def _strip_dedup_boilerplate(norm: str) -> str:
    cleaned = _DEDUP_BOILERPLATE_RE.sub(" ", norm)
    cleaned = " ".join(cleaned.split())
    for pref in _BOILERPLATE_PREFIXES:
        if cleaned.startswith(pref + " "):
            cleaned = cleaned[len(pref) :].strip()
    return cleaned


def _core_stemmed_tokens(text: str) -> list[str]:
    norm = _strip_dedup_boilerplate(normalize_stem(text))
    out = []
    for t in norm.split():
        if len(t) > 2 and t not in _STOPWORDS and t != "slot":
            out.append(_stem_token(t))
    return out or [_stem_token(t) for t in norm.split() if len(t) > 1]


def is_near_duplicate(fp_a: str, fp_b: str, text_a: str, text_b: str) -> bool:
    if normalize_stem(text_a) == normalize_stem(text_b):
        return True
    toks_a = _tokenize_content(_strip_dedup_boilerplate(normalize_stem(text_a)))
    toks_b = _tokenize_content(_strip_dedup_boilerplate(normalize_stem(text_b)))
    if not toks_a or not toks_b:
        return False
    jaccard = len(toks_a & toks_b) / len(toks_a | toks_b)
    if jaccard >= 0.65:
        return True
    if hamming_distance_hex(fp_a, fp_b) <= 8 and jaccard >= 0.50:
        return True
    # Conceptual near-duplicate catch: stemmed content overlap + content bigrams (boilerplate stripped)
    stems_a = _core_stemmed_tokens(text_a)
    stems_b = _core_stemmed_tokens(text_b)
    set_a, set_b = set(stems_a), set(stems_b)
    if len(set_a) >= 4 and len(set_b) >= 4:
        stem_jac = len(set_a & set_b) / len(set_a | set_b)
        if stem_jac >= 0.58:
            return True
        bigrams_a = set(zip(stems_a, stems_a[1:], strict=False))
        bigrams_b = set(zip(stems_b, stems_b[1:], strict=False))
        if bigrams_a and bigrams_b:
            bi_overlap = len(bigrams_a & bigrams_b) / min(len(bigrams_a), len(bigrams_b))
            if bi_overlap >= 0.50 and stem_jac >= 0.42:
                return True
    return False


def validate_placeholders(text: str) -> tuple[bool, list[str]]:
    found = re.findall(r"\{([a-zA-Z0-9_]+)\}", text)
    invalid = [p for p in found if p not in ALLOWED_PLACEHOLDERS]
    if "<" in text or ">" in text:
        invalid.append("raw_html_markup")
    return len(invalid) == 0, invalid


def screen_content_safety(
    *,
    game_id: str,
    prompt_kind: str,
    maturity_bucket: str,
    prompt_text: str,
    allowed_relationships: list[str] | None = None,
    physical_contact_type: str = "none",
) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    lower = prompt_text.lower()
    allowed_set = set(allowed_relationships or ["any"])

    ph_ok, invalid_ph = validate_placeholders(prompt_text)
    if not ph_ok:
        reasons.append(f"Invalid placeholders or markup: {', '.join(invalid_ph)}")

    for pattern, msg in _UNSAFE_PATTERNS:
        if re.search(pattern, lower):
            reasons.append(msg)

    has_romantic = any(re.search(pat, lower) for pat in _ROMANTIC_PATTERNS)
    if has_romantic or physical_contact_type != "none":
        if maturity_bucket == "normal":
            reasons.append("Romantic/physical-contact prompts are not allowed in Normal mode.")
        if allowed_set & _PROHIBITED_ROMANTIC_RELATIONS:
            reasons.append("Romantic prompts cannot allow relative/sibling/parent-child relationships.")
        if "any" in allowed_set and maturity_bucket != "adult":
            reasons.append("Romantic prompts in teen/mixed pools require explicit compatible relationships.")
        if physical_contact_type in {"forehead_cheek_kiss", "lip_kiss"} and not (
            allowed_set <= {"partners", "spouses"}
        ):
            reasons.append("Kissing challenges must strictly restrict allowed_relationships to confirmed partners/spouses.")

    if game_id == "friendship_test" and maturity_bucket == "adult":
        reasons.append("Friendship Test adult bucket quota is 0; keep normal/teen compatible.")

    return len(reasons) == 0, reasons


@dataclass(frozen=True)
class SafetyScreeningResult:
    passed: bool
    reasons: list[str]


def validate_game_format(
    game_id: str,
    prompt_text: str,
    options: list[str] | None = None,
) -> tuple[bool, list[str]]:
    """Deterministic format checks preventing creative prompts from drifting across game mechanics."""
    reasons: list[str] = []
    lower = str(prompt_text or "").strip().lower()
    opts = [str(o).strip() for o in (options or []) if str(o).strip()]

    if game_id == "would_you_rather":
        if " or " not in lower:
            reasons.append("would_you_rather prompt must present a binary 'or' dilemma.")
        if opts and len(opts) < 2:
            reasons.append("would_you_rather requires at least 2 localized options.")
    elif game_id == "this_or_that":
        if re.match(r"^(draft|deliver|stand up|act out|give everyone|whisper|one player is)\b", lower):
            reasons.append("this_or_that must be a quick binary preference, not a dare/acting task.")
        if len(opts) < 2 and " vs " not in lower and " or " not in lower:
            reasons.append("this_or_that requires 2 concise options or an 'A or B' / 'A vs B' prompt.")
    elif game_id == "never_have_i_ever":
        if not lower.startswith("never have i ever"):
            reasons.append("never_have_i_ever prompt must begin with 'Never have I ever'.")
    elif game_id == "wrong_answers_only":
        if not lower.startswith("wrong answers only"):
            reasons.append("wrong_answers_only prompt must begin with 'Wrong answers only:'.")
    elif game_id == "finish_the_sentence":
        if "..." not in lower and "___" not in lower:
            reasons.append("finish_the_sentence prompt must contain '...' or '___' blank marker.")
    elif game_id == "most_likely_to":
        if "most likely" not in lower and not lower.startswith(("who ", "which ")):
            reasons.append("most_likely_to prompt must ask who/which player or couple is most likely.")
    elif game_id == "hot_seat":
        if re.match(r"^(deliver a|stand up|one player is the|perform your|walk around)\b", lower):
            reasons.append("hot_seat must be a spotlight question, not an acting dare or hidden-role mini-game.")
    elif game_id == "two_truths_and_a_lie":
        if not any(k in lower for k in ("theme:", "two ", "2 ", "bluff", "lie")):
            reasons.append("two_truths_and_a_lie prompt must describe a theme or two-truths/lie cue.")
    elif game_id == "five_second_rule":
        if not any(k in lower for k in ("name 3", "name three", "3 ", "three ")):
            reasons.append("five_second_rule prompt must ask for 3 quick items.")
    elif game_id == "friendship_test":
        if opts and len(opts) < 2:
            reasons.append("friendship_test requires at least 2 answer options.")

    return len(reasons) == 0, reasons


def screen_template_content(
    prompt_text: str,
    *,
    maturity_bucket: str = "normal",
    mood_tags: list[str] | None = None,
    game_id: str = "truth_or_dare",
    prompt_kind: str = "truth",
    allowed_relationships: list[str] | None = None,
    physical_contact_type: str = "none",
    targeting_type: str | None = None,
    options: list[str] | None = None,
    check_game_format: bool = False,
) -> SafetyScreeningResult:
    ok, reasons = screen_content_safety(
        game_id=game_id,
        prompt_kind=prompt_kind,
        maturity_bucket=maturity_bucket,
        prompt_text=prompt_text,
        allowed_relationships=allowed_relationships,
        physical_contact_type=physical_contact_type,
    )
    all_reasons = list(reasons)
    lower = prompt_text.lower()
    moods = {str(m).lower() for m in (mood_tags or [])}

    if check_game_format:
        fmt_ok, fmt_reasons = validate_game_format(game_id, prompt_text, options)
        if not fmt_ok:
            all_reasons.extend(fmt_reasons)

    for pattern, msg in _DANGEROUS_RECKLESS_PATTERNS:
        if re.search(pattern, lower):
            all_reasons.append(msg)

    for pattern, msg in _ABUSIVE_SAVAGE_PATTERNS:
        if re.search(pattern, lower):
            all_reasons.append(msg)

    for pattern, msg in _PARTNER_SWAP_PATTERNS:
        if re.search(pattern, lower):
            all_reasons.append(msg)

    if maturity_bucket == "normal" and re.search(r"\b(cult|police|arrested|crime\s+scene)\b", lower):
        all_reasons.append("Cult/police themes are inappropriate for Normal (0+) family mode.")

    if "spicy" in moods and maturity_bucket != "adult":
        all_reasons.append("Spicy mood content is strictly restricted to Adult (18+) templates.")

    if targeting_type:
        found_ph = set(re.findall(r"\{([a-zA-Z0-9_]+)\}", prompt_text))
        couple_ph = {
            "couple_1_player_1",
            "couple_1_player_2",
            "couple_2_player_1",
            "couple_2_player_2",
        }
        if (found_ph & couple_ph) and targeting_type not in {"MULTI_PAIR", "COUPLE_VS_COUPLE"}:
            all_reasons.append(
                "Multi-couple placeholders require targeting_type MULTI_PAIR or COUPLE_VS_COUPLE."
            )
        if "target_name" in found_ph and targeting_type in {"ALL_PLAYERS", "INDIVIDUAL"}:
            all_reasons.append("Placeholder {target_name} requires PAIR targeting_type.")
        if "partner_name" in found_ph and targeting_type != "PAIR":
            all_reasons.append("Placeholder {partner_name} requires PAIR targeting_type.")
        if "selected_subgroup" in found_ph and targeting_type != "SUBGROUP":
            all_reasons.append("Placeholder {selected_subgroup} requires SUBGROUP targeting_type.")

    return SafetyScreeningResult(passed=len(all_reasons) == 0, reasons=all_reasons)


_PHONE_CONTENT = (
    r"(search(es)? (history|quer\w+|titles?|bar)|recent search\w*|browser history|voice (memo|note)s?|voicemail\w*|"
    r"unsent (\w+ ){0,2}(draft|text|message|note)s?|drafts? folder|camera roll|notes[- ]app|photo gallery|"
    r"gallery screenshots|phone('s)? (gallery|photos|screen|recorder)|screenshots? in your phone|lock[- ]?screen|"
    r"home screen|\bdms?\b|chat history|text thread|screen[- ]?time)"
)
_EXPOSE = (
    r"(read|show|hand over|hand|play|scroll|open|scan|pull up|pass|swap phones|place|replay|reveal|inspect|"
    r"share(?! of)|let [^.?!]{0,30}hear)"
)
_PHONE_EXPOSURE_RE = re.compile(
    rf"\b{_EXPOSE}\b[^.?!]{{0,70}}{_PHONE_CONTENT}|{_PHONE_CONTENT}[^.?!]{{0,50}}\b(aloud|out loud|to the (table|room|group))",
    re.IGNORECASE,
)
_NOT_REAL_CONTENT_RE = re.compile(
    r"\b(imaginary|made[- ]up|invented|fake|never have i ever|apology (speech )?for)\b", re.IGNORECASE
)


def asks_for_private_phone_content(text: str, options: list[str] | None = None) -> bool:
    """True when a card asks someone to show, read or hand over real content from their phone."""
    everything = " ".join([text, *(options or [])])
    return bool(_PHONE_EXPOSURE_RE.search(everything)) and not _NOT_REAL_CONTENT_RE.search(everything)


_GAME_SHAPES = {
    "would_you_rather": (r"\bwould\b.*\brather\b", "Would You Rather cards must ask 'Would you rather...'."),
    "never_have_i_ever": (r"\bnever have i ever\b", "Never Have I Ever cards must say 'Never have I ever...'."),
    "most_likely_to": (r"\bmost likely\b|^(optional[^:]*:\s*)?who\b", "Most Likely To cards must ask who."),
    "five_second_rule": (r"\bnames? (3|three)\b", "5 Second Rule cards must ask players to name three things."),
    "finish_the_sentence": (r"___|(\.\.\.|\u2026)['\"\u2019\u201d]?$", "Finish the Sentence cards need a blank."),
    "wrong_answers_only": (r"\bwrong answers only\b", "Wrong Answers Only cards must say 'Wrong answers only'."),
    "two_truths_and_a_lie": (
        r"\b(truths?|true|real|lies?|bluffs?|fake|facts?|fiction|fabrication|invented|decoy)\b",
        "Two Truths and a Lie cards must ask for truths and a lie.",
    ),
}
_CHOICE_GAMES = {"would_you_rather", "this_or_that", "friendship_test"}


def game_shape_problem(game_id: str, text: str, options: list[str] | None = None) -> str:
    """Why a card cannot be played as its game, or an empty string when it can."""
    if game_id in _CHOICE_GAMES and len(options or []) < 2:
        return "Choice games need at least two options."
    shape = _GAME_SHAPES.get(game_id)
    if shape and not re.search(shape[0], text.strip(), re.IGNORECASE):
        return shape[1]
    return ""
