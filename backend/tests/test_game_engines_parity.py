import json
from pathlib import Path

from apps.games.engines.base import EngineContext, RoundActionInput
from apps.games.registry import get_engine, list_game_definitions

VECTORS_PATH = Path(__file__).resolve().parents[2] / "docs" / "games" / "parity_vectors.json"


def test_all_12_games_registered():
    defs = list_game_definitions()
    assert len(defs) == 12


def test_parity_vectors():
    data = json.loads(VECTORS_PATH.read_text(encoding="utf-8"))
    for vec in data["vectors"]:
        engine = get_engine(vec["game_slug"])
        ctx = EngineContext(
            players=vec["players"],
            maturity_mode="normal",
            device_mode="pass_the_phone",
            configuration={},
        )
        elig = engine.validate(ctx)
        if vec.get("expected_eligible") is False:
            assert elig.eligible is False, vec["name"]
            continue

        assert elig.eligible is True, vec["name"]
        engine_state = engine.initialize(ctx)
        round_state = engine.create_round(
            engine_state,
            active_player_id=vec.get("active_player_id"),
            target_player_id=None,
            prompt_payload={"prompt_text": "Test prompt"},
        )

        hidden_keys = vec.get("assert_hidden_before_reveal", [])
        for act in vec["actions"]:
            if act["type"] == "reveal" and hidden_keys:
                for k in hidden_keys:
                    assert k not in round_state.public_state, f"{vec['name']} leaked {k}"

            result = engine.apply_action(
                round_state,
                RoundActionInput(
                    action_type=act["type"],
                    actor_id=act.get("actor_id"),
                    payload=act.get("payload", {}),
                ),
            )
            round_state = result.round_state

        assert round_state.status == vec["expected_final_status"], vec["name"]
        assert round_state.score_deltas == vec["expected_score_deltas"], vec["name"]
        for key in vec.get("expected_public_keys", []):
            assert key in round_state.public_state, f"{vec['name']} missing {key}"
        if "expected_can_switch" in vec:
            assert engine.can_switch(engine_state, round_state) is vec["expected_can_switch"]
