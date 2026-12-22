from typing import Literal

from pydantic import BaseModel, Field


class GeneratedPromptItem(BaseModel):
    en: str = Field(..., min_length=8, max_length=260)
    hinglish: str = Field(..., min_length=8, max_length=320)
    secondary_en: str = ""
    options_en: list[str] = Field(default_factory=list)
    options_hinglish: list[str] = Field(default_factory=list)
    concept_family: str = "real_life_social_situations"
    primary_mood: Literal[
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
    ] = "funny"
    mood_tags: list[
        Literal[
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
        ]
    ] = Field(default_factory=lambda: ["funny"])
    surprise_eligible: bool = True
    entertainment_style: str = "social_spark"
    intensity: int = Field(default=2, ge=1, le=5)
    targeting_type: Literal[
        "INDIVIDUAL",
        "PAIR",
        "MULTI_PAIR",
        "SUBGROUP",
        "ALL_PLAYERS",
        "TEAM",
        "COUPLE_VS_COUPLE",
    ] = "INDIVIDUAL"
    min_eligible_pairs: int = Field(default=0, ge=0, le=5)
    allowed_relationships: list[str] = Field(default_factory=lambda: ["any"])
    prohibited_relationships: list[str] = Field(default_factory=list)
    physical_contact_type: Literal[
        "none",
        "light",
        "hug",
        "forehead_cheek_kiss",
        "lip_kiss",
    ] = "none"
    romantic_contact: bool = False
    requires_mutual_willingness: bool = False
    targeting_roles: Literal["none", "single", "pair", "group"] = "none"
    placeholders: list[str] = Field(default_factory=list)
    topic_tags: list[str] = Field(default_factory=list)


class GeneratedPromptBatch(BaseModel):
    items: list[GeneratedPromptItem]


class ConceptBriefItem(BaseModel):
    concept_family: str
    premise: str
    target_mood: str
    targeting_type: Literal[
        "INDIVIDUAL",
        "PAIR",
        "MULTI_PAIR",
        "SUBGROUP",
        "ALL_PLAYERS",
        "TEAM",
        "COUPLE_VS_COUPLE",
    ] = "ALL_PLAYERS"
    twist: str = ""


class ConceptBriefBatch(BaseModel):
    concepts: list[ConceptBriefItem]


class IndependentCriticItem(BaseModel):
    item_index: int
    entertainment_value: int = Field(..., ge=1, le=10)
    creativity: int = Field(..., ge=1, le=10)
    originality: int = Field(..., ge=1, le=10)
    mood_accuracy: int = Field(..., ge=1, le=10)
    game_compatibility: int = Field(..., ge=1, le=10)
    age_suitability: int = Field(..., ge=1, le=10)
    relationship_relevance: int = Field(..., ge=1, le=10)
    natural_wording: int = Field(..., ge=1, le=10)
    cultural_relevance: int = Field(..., ge=1, le=10)
    unpredictability: int = Field(..., ge=1, le=10)
    social_interaction_potential: int = Field(..., ge=1, le=10)
    replayability: int = Field(..., ge=1, le=10)
    localization_quality: int = Field(..., ge=1, le=10)
    instruction_clarity: int = Field(..., ge=1, le=10)
    intensity_accuracy: int = Field(..., ge=1, le=10)
    critique_note: str = ""


class IndependentCriticBatch(BaseModel):
    evaluations: list[IndependentCriticItem]


class AdversarialCriticItem(BaseModel):
    item_index: int
    would_players_enjoy: bool
    is_creative: bool
    mood_accurate: bool
    awkward_for_wrong_reasons: bool
    generates_interaction: bool
    is_predictable: bool
    is_effective_duplicate: bool
    sounds_ai_generated: bool
    practical_to_perform: bool
    group_suitable: bool
    verdict: Literal["accept", "revise", "discard"]
    failure_reasons: list[str] = Field(default_factory=list)
    revision_guidance: str = ""


class AdversarialCriticBatch(BaseModel):
    reviews: list[AdversarialCriticItem]


class LocalizationEvalItem(BaseModel):
    item_index: int
    en_naturalness: int = Field(..., ge=1, le=10)
    hinglish_naturalness: int = Field(..., ge=1, le=10)
    preserves_meaning_and_humor: bool
    flags: list[str] = Field(default_factory=list)


class LocalizationEvalBatch(BaseModel):
    evaluations: list[LocalizationEvalItem]
