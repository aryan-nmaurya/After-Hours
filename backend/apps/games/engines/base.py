from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class EligibilityResult:
    eligible: bool
    reasons: list[str] = field(default_factory=list)


@dataclass
class EngineContext:
    players: list[str]
    maturity_mode: str = "normal"
    device_mode: str = "pass_the_phone"
    configuration: dict[str, Any] = field(default_factory=dict)


@dataclass
class RoundActionInput:
    action_type: str
    actor_id: str | None = None
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class RoundState:
    game_slug: str
    status: str = "PRESENTED"
    active_player_id: str | None = None
    target_player_id: str | None = None
    public_state: dict[str, Any] = field(default_factory=dict)
    private_state: dict[str, Any] = field(default_factory=dict)
    score_deltas: dict[str, int] = field(default_factory=dict)
    needs_prompt_kind: str | None = None
    needs_next_prompt: bool = False


@dataclass
class RoundTransitionResult:
    round_state: RoundState
    finished: bool = False


class BaseGameEngine:
    slug: str = ""
    name: str = ""
    tagline: str = ""
    description: str = ""
    min_players: int = 2
    max_players: int = 20
    supports_offline: bool = True
    supports_pass_and_play: bool = True
    supports_multi_device: bool = True
    supports_adult: bool = True
    is_group_round: bool = False
    accent_color: str = "#8B5CF6"

    def validate(self, context: EngineContext) -> EligibilityResult:
        reasons: list[str] = []
        if len(context.players) < self.min_players:
            reasons.append(f"{self.name} requires at least {self.min_players} players.")
        if len(context.players) > self.max_players:
            reasons.append(f"{self.name} supports at most {self.max_players} players.")
        return EligibilityResult(eligible=len(reasons) == 0, reasons=reasons)

    def initialize(self, context: EngineContext) -> dict[str, Any]:
        return {
            "game_slug": self.slug,
            "players": list(context.players),
            "configuration": dict(context.configuration),
            "rounds_played": 0,
        }

    def create_round(
        self,
        engine_state: dict[str, Any],
        *,
        active_player_id: str | None,
        target_player_id: str | None,
        prompt_payload: dict[str, Any] | None = None,
    ) -> RoundState:
        return RoundState(
            game_slug=self.slug,
            status="PRESENTED",
            active_player_id=None if self.is_group_round else active_player_id,
            target_player_id=target_player_id,
            public_state={"prompt": prompt_payload or {}},
            private_state={},
            score_deltas={},
        )

    def allowed_actions(self, round_state: RoundState, actor_id: str | None = None) -> list[str]:
        if round_state.status in {"COMPLETED", "SKIPPED"}:
            return []
        return ["complete", "skip"]

    def apply_action(
        self, round_state: RoundState, action: RoundActionInput
    ) -> RoundTransitionResult:
        if round_state.status in {"COMPLETED", "SKIPPED"}:
            raise ValueError("Round is already finished.")
        if action.action_type == "skip":
            round_state.status = "SKIPPED"
            round_state.needs_next_prompt = False
            return RoundTransitionResult(round_state=round_state, finished=True)
        if action.action_type == "complete":
            round_state.status = "COMPLETED"
            round_state.needs_next_prompt = False
            return RoundTransitionResult(round_state=round_state, finished=True)
        return self._handle_action(round_state, action)

    def _handle_action(
        self, round_state: RoundState, action: RoundActionInput
    ) -> RoundTransitionResult:
        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")

    def complete_round(
        self, engine_state: dict[str, Any], round_state: RoundState
    ) -> dict[str, Any]:
        updated = dict(engine_state)
        updated["rounds_played"] = int(updated.get("rounds_played", 0)) + 1
        return updated

    def can_switch(self, engine_state: dict[str, Any], round_state: RoundState | None) -> bool:
        if round_state is None:
            return True
        return round_state.status in {"COMPLETED", "SKIPPED"}

    def results(self, engine_state: dict[str, Any], players: list[dict[str, Any]]) -> dict[str, Any]:
        ranked = sorted(players, key=lambda p: (-int(p.get("score", 0)), p.get("seat_order", 0)))
        return {
            "game_slug": self.slug,
            "rounds_played": engine_state.get("rounds_played", 0),
            "leaderboard": [
                {"player_id": p["id"], "display_name": p["display_name"], "score": p.get("score", 0)}
                for p in ranked
            ],
        }
