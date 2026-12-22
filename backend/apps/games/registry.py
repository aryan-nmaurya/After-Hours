from apps.games.engines.base import BaseGameEngine
from apps.games.engines.core_games import (
    FinishTheSentenceEngine,
    FiveSecondRuleEngine,
    FriendshipTestEngine,
    HotSeatEngine,
    MostLikelyToEngine,
    NeverHaveIEverEngine,
    RapidFireEngine,
    ThisOrThatEngine,
    TruthOrDareEngine,
    TwoTruthsAndALieEngine,
    WouldYouRatherEngine,
    WrongAnswersOnlyEngine,
)

_ENGINES: dict[str, BaseGameEngine] = {
    engine.slug: engine
    for engine in [
        TruthOrDareEngine(),
        NeverHaveIEverEngine(),
        MostLikelyToEngine(),
        WouldYouRatherEngine(),
        ThisOrThatEngine(),
        RapidFireEngine(),
        FiveSecondRuleEngine(),
        HotSeatEngine(),
        WrongAnswersOnlyEngine(),
        FinishTheSentenceEngine(),
        TwoTruthsAndALieEngine(),
        FriendshipTestEngine(),
    ]
}


def get_engine(slug: str) -> BaseGameEngine:
    if slug not in _ENGINES:
        raise KeyError(f"Unknown game slug: {slug}")
    return _ENGINES[slug]


def list_engines() -> list[BaseGameEngine]:
    return list(_ENGINES.values())


def list_game_definitions() -> list[dict]:
    return [
        {
            "slug": e.slug,
            "name": e.name,
            "tagline": e.tagline,
            "description": e.description,
            "min_players": e.min_players,
            "max_players": e.max_players,
            "supports_offline": e.supports_offline,
            "supports_pass_and_play": e.supports_pass_and_play,
            "supports_multi_device": e.supports_multi_device,
            "supports_adult": e.supports_adult,
            "is_group_round": e.is_group_round,
            "accent_color": e.accent_color,
        }
        for e in _ENGINES.values()
    ]
