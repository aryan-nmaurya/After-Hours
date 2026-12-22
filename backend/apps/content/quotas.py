# Release target revised on 2026-12-22 to 15,000 English templates (12,000 core + 3,000 relationship).
# The "core_20k" / "5k" names are stored identifiers kept for database compatibility.
QUOTA_MATRIX: dict[tuple[str, str], dict[str, int]] = {
    ("truth_or_dare", "truth"): {"normal": 300, "teen": 720, "adult": 780},
    ("truth_or_dare", "dare"): {"normal": 240, "teen": 720, "adult": 840},
    ("never_have_i_ever", "statement"): {"normal": 240, "teen": 720, "adult": 840},
    ("most_likely_to", "nomination"): {"normal": 240, "teen": 600, "adult": 600},
    ("would_you_rather", "dilemma"): {"normal": 240, "teen": 480, "adult": 480},
    ("this_or_that", "binary"): {"normal": 180, "teen": 240, "adult": 180},
    ("rapid_fire", "rapid"): {"normal": 180, "teen": 300, "adult": 240},
    ("five_second_rule", "five_second"): {"normal": 180, "teen": 240, "adult": 180},
    ("hot_seat", "hot_seat"): {"normal": 60, "teen": 240, "adult": 300},
    ("wrong_answers_only", "wrong_answer"): {"normal": 120, "teen": 180, "adult": 180},
    ("finish_the_sentence", "sentence"): {"normal": 120, "teen": 120, "adult": 120},
    ("two_truths_and_a_lie", "theme"): {"normal": 120, "teen": 60, "adult": 60},
    ("friendship_test", "preference"): {"normal": 180, "teen": 180, "adult": 0},
}

ADULT_8K_CATEGORY_BREAKDOWN: dict[str, int] = {
    "bold_personal": 960,
    "romantic_flirting": 720,
    "dating_experiences": 720,
    "couple_challenges": 720,
    "funny_adult": 600,
    "multi_couple_group": 480,
    "deep_intimate": 360,
    "awkward_confessions": 240,
}

EXPANSION_5K_QUOTAS: dict[str, int] = {
    "couple_romantic_questions": 480,
    "romantic_dares_kissing": 360,
    "multi_couple_challenges": 480,
    "couple_vs_couple_competitions": 360,
    "relationship_compatibility": 300,
    "bold_relationship_questions": 300,
    "mixed_group_relationship": 360,
    "romantic_memories": 180,
    "creative_couple_activities": 180,
}

LOCALES = ("en",)
MATURITY_BUCKETS = ("normal", "teen", "adult")

MOOD_TAGS = (
    "funny",
    "reckless",
    "savage",
    "romantic",
    "spicy",
    "awkward",
    "deep",
    "chaotic",
    "competitive",
    "wholesome",
    "nostalgic",
    "icebreaker",
    "mysterious",
)

LEGACY_MOOD_ALIASES: dict[str, str] = {
    "emotional": "deep",
    "mature": "spicy",
}

MOOD_DEFINITIONS: dict[str, dict[str, object]] = {
    "funny": {"label": "Funny", "adult_only": False, "base_weight": 1.4},
    "reckless": {"label": "Reckless", "adult_only": False, "base_weight": 1.1},
    "savage": {"label": "Savage", "adult_only": False, "base_weight": 1.1},
    "romantic": {"label": "Romantic", "adult_only": False, "base_weight": 1.2},
    "spicy": {"label": "Spicy (18+)", "adult_only": True, "base_weight": 1.0},
    "awkward": {"label": "Awkward", "adult_only": False, "base_weight": 1.1},
    "deep": {"label": "Deep", "adult_only": False, "base_weight": 0.9},
    "chaotic": {"label": "Chaotic", "adult_only": False, "base_weight": 1.2},
    "competitive": {"label": "Competitive", "adult_only": False, "base_weight": 1.0},
    "wholesome": {"label": "Wholesome", "adult_only": False, "base_weight": 0.95},
    "nostalgic": {"label": "Nostalgic", "adult_only": False, "base_weight": 0.85},
    "icebreaker": {"label": "Icebreaker", "adult_only": False, "base_weight": 0.9},
    "mysterious": {"label": "Mysterious", "adult_only": False, "base_weight": 1.0},
}


def total_quota_summary() -> dict:
    normal = sum(v["normal"] for v in QUOTA_MATRIX.values())
    teen = sum(v["teen"] for v in QUOTA_MATRIX.values())
    adult = sum(v["adult"] for v in QUOTA_MATRIX.values())
    core_total = normal + teen + adult
    exp_total = sum(EXPANSION_5K_QUOTAS.values())
    combined_total = core_total + exp_total
    return {
        # Preserve top-level core_20k keys for backward compatibility
        "normal": normal,
        "teen": teen,
        "adult": adult,
        "total": core_total,
        "localized_total": core_total * len(LOCALES),
        "core_20k": {
            "normal": normal,
            "teen": teen,
            "adult": adult,
            "total": core_total,
            "localized_total": core_total * len(LOCALES),
        },
        "expansion_5k": {
            "total": exp_total,
            "localized_total": exp_total * len(LOCALES),
            "categories": EXPANSION_5K_QUOTAS,
        },
        "combined": {
            "total": combined_total,
            "localized_total": combined_total * len(LOCALES),
        },
    }
