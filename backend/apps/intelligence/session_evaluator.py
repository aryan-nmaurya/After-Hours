from __future__ import annotations

import statistics

from django.db import transaction

from apps.accounts.models import UserAccount
from apps.game_sessions.services import apply_round_action, create_session_draft, start_session
from apps.players.models import PlayerProfile
from apps.relationships.models import ConfirmationState, PlayerRelationship, RelationshipType

SIMULATION_SCENARIOS = [
    {
        "name": "friends_single_game_mix_moods_en",
        "maturity_mode": "teen",
        "locale": "en",
        "games": ["truth_or_dare"],
        "rotation_mode": "single",
        "mood_mode": "mix",
        "moods": ["funny", "reckless", "savage", "chaotic"],
        "group_type": "friends_4",
    },
    {
        "name": "multi_couple_mixed_games_adult_english",
        "maturity_mode": "adult",
        "locale": "en",
        "games": ["truth_or_dare", "never_have_i_ever", "most_likely_to", "would_you_rather"],
        "rotation_mode": "random",
        "mood_mode": "surprise",
        "moods": [],
        "group_type": "multi_couple_friends_6",
    },
    {
        "name": "family_normal_surprise_english",
        "maturity_mode": "normal",
        "locale": "en",
        "games": ["truth_or_dare", "most_likely_to", "would_you_rather", "this_or_that"],
        "rotation_mode": "random",
        "mood_mode": "surprise",
        "moods": [],
        "group_type": "family_4",
    },
]


def run_session_simulations(*, round_targets: list[int] | None = None) -> list[dict]:
    """Simulate 30/50/100-round gameplay sessions cleanly inside savepoint rollbacks."""
    targets = round_targets or [30, 50, 100]
    results: list[dict] = []

    for scenario in SIMULATION_SCENARIOS:
        for max_rounds in targets:
            sid = transaction.savepoint()
            try:
                owner = UserAccount.objects.create_user(display_name=f"SimHost_{scenario['name']}")
                if scenario["group_type"] == "multi_couple_friends_6":
                    p1 = PlayerProfile.objects.create(owner=owner, display_name="Aarav", age=25)
                    p2 = PlayerProfile.objects.create(owner=owner, display_name="Ananya", age=24)
                    p3 = PlayerProfile.objects.create(owner=owner, display_name="Rohan", age=26)
                    p4 = PlayerProfile.objects.create(owner=owner, display_name="Priya", age=24)
                    p5 = PlayerProfile.objects.create(owner=owner, display_name="Sneha", age=25)
                    p6 = PlayerProfile.objects.create(owner=owner, display_name="Karan", age=26)
                    for a, b in ((p1, p2), (p3, p4)):
                        PlayerRelationship.objects.create(
                            owner=owner,
                            player_a=a,
                            player_b=b,
                            label_a_to_b=RelationshipType.PARTNERS,
                            label_b_to_a=RelationshipType.PARTNERS,
                            confirmation_state=ConfirmationState.CONFIRMED,
                        )
                    PlayerRelationship.objects.create(
                        owner=owner,
                        player_a=p1,
                        player_b=p3,
                        label_a_to_b=RelationshipType.SIBLINGS,
                        label_b_to_a=RelationshipType.SIBLINGS,
                        confirmation_state=ConfirmationState.CONFIRMED,
                    )
                    profiles = [p1, p2, p3, p4, p5, p6]
                elif scenario["group_type"] == "family_4":
                    p1 = PlayerProfile.objects.create(owner=owner, display_name="Mom", age=48)
                    p2 = PlayerProfile.objects.create(owner=owner, display_name="Dad", age=50)
                    p3 = PlayerProfile.objects.create(owner=owner, display_name="SiblingA", age=16)
                    p4 = PlayerProfile.objects.create(owner=owner, display_name="SiblingB", age=14)
                    PlayerRelationship.objects.create(
                        owner=owner,
                        player_a=p3,
                        player_b=p4,
                        label_a_to_b=RelationshipType.SIBLINGS,
                        label_b_to_a=RelationshipType.SIBLINGS,
                        confirmation_state=ConfirmationState.CONFIRMED,
                    )
                    profiles = [p1, p2, p3, p4]
                else:
                    profiles = [
                        PlayerProfile.objects.create(owner=owner, display_name=f"Friend{i}", age=17)
                        for i in range(1, 5)
                    ]

                sess = create_session_draft(
                    owner,
                    {
                        "player_ids": [str(p.id) for p in profiles],
                        "maturity_mode": scenario["maturity_mode"],
                        "locale": scenario["locale"],
                        "rotation_mode": scenario["rotation_mode"],
                        "selected_games": scenario["games"],
                        "mood_mode": scenario["mood_mode"],
                        "selected_moods": scenario["moods"],
                    },
                )
                start_session(sess)

                seen_tpls: list[str] = []
                moods_played: list[str] = []
                exhausted_rounds = 0

                for step in range(max_rounds):
                    sess.refresh_from_db()
                    rnd = sess.rounds.order_by("-round_number").first()
                    if rnd and rnd.game_slug == "truth_or_dare" and rnd.status == "SELECTING":
                        choice = "truth" if step % 2 == 0 else "dare"
                        sess = apply_round_action(
                            sess,
                            action_type="choose_kind",
                            actor_id=str(rnd.active_player_id) if rnd.active_player_id else None,
                            payload={"kind": choice},
                            expected_revision=sess.state_revision,
                            idempotency_key=f"sim-choose-{scenario['name']}-{max_rounds}-{step}",
                        )
                        sess.refresh_from_db()
                        rnd = sess.rounds.order_by("-round_number").first()
                    if rnd:
                        if rnd.template_id:
                            seen_tpls.append(str(rnd.template_id))
                        if rnd.rendered_payload.get("pool_exhausted"):
                            exhausted_rounds += 1
                        m = rnd.rendered_payload.get("selected_mood")
                        if m:
                            moods_played.append(str(m))
                    sess = apply_round_action(
                        sess,
                        action_type="skip",
                        actor_id=None,
                        payload={},
                        expected_revision=sess.state_revision,
                        idempotency_key=f"sim-{scenario['name']}-{max_rounds}-{step}",
                    )

                dup_count = len(seen_tpls) - len(set(seen_tpls))
                turn_counts = list(sess.players.values_list("turn_count", flat=True))
                intensities = list(sess.recent_intensities or [])

                max_consec_mood = 1
                cur_streak = 1
                for i in range(1, len(moods_played)):
                    if moods_played[i] == moods_played[i - 1]:
                        cur_streak += 1
                        max_consec_mood = max(max_consec_mood, cur_streak)
                    else:
                        cur_streak = 1

                results.append(
                    {
                        "scenario": scenario["name"],
                        "target_rounds": max_rounds,
                        "rounds_simulated": max_rounds,
                        "unique_templates_presented": len(set(seen_tpls)),
                        "duplicate_templates": dup_count,
                        "exhausted_fallback_rounds": exhausted_rounds,
                        "unique_moods_played": len(set(moods_played)),
                        "mood_sequence_sample": moods_played[:12],
                        "max_consecutive_same_mood": max_consec_mood if moods_played else 0,
                        "turn_spread": (max(turn_counts) - min(turn_counts)) if turn_counts else 0,
                        "intensity_stdev": round(statistics.pstdev(intensities), 2) if len(intensities) > 1 else 0.0,
                    }
                )
            finally:
                transaction.savepoint_rollback(sid)

    return results
