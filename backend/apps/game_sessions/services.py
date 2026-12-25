from __future__ import annotations

import random
import uuid
from datetime import timedelta

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from afterhours.exceptions import DomainRuleError, RevisionConflictError
from apps.analytics.models import AnalyticsEvent
from apps.content.models import MaturityBucket, QuestionTemplate
from apps.content.mood_engine import MoodOrchestrationEngine
from apps.content.quotas import MOOD_DEFINITIONS
from apps.content.retrieval import (
    QuestionRetrievalEngine,
    invalidate_session_pools,
    parse_couple_vs_couple_meta,
    session_profiles,
)
from apps.content.selector import cap_maturity, compute_max_allowed_maturity
from apps.game_sessions.models import (
    GameRound,
    GameSession,
    RoundAction,
    SessionPlayer,
    SessionStatus,
)
from apps.games.engines.base import EngineContext, RoundActionInput, RoundState
from apps.games.registry import get_engine, list_engines, list_game_definitions
from apps.history.models import QuestionExposure
from apps.multiplayer.broadcast import broadcast_room_event
from apps.players.models import PlayerProfile


def validate_session_eligibility(session: GameSession) -> list[dict]:
    players = list(session.players.filter(is_active=True).order_by("seat_order"))
    player_ids = [str(p.id) for p in players]
    profiles = session_profiles(session)
    capped_mode = compute_max_allowed_maturity(profiles)

    results = []
    for engine in list_engines():
        ctx = EngineContext(
            players=player_ids,
            maturity_mode=capped_mode,
            device_mode=session.device_mode,
            configuration=session.configuration or {},
        )
        elig = engine.validate(ctx)
        reasons = list(elig.reasons)
        eligible = elig.eligible
        if session.device_mode == "multi_device" and not engine.supports_multi_device:
            eligible = False
            reasons.append(f"{engine.name} does not support multi-device mode.")
        results.append(
            {
                "slug": engine.slug,
                "name": engine.name,
                "eligible": eligible,
                "reasons": reasons,
                "min_players": engine.min_players,
            }
        )
    return results


def _choose_next_game(session: GameSession, rng: random.Random) -> str:
    selected = list((session.configuration or {}).get("selected_games") or ["truth_or_dare"])
    elig_map = {g["slug"]: g["eligible"] for g in validate_session_eligibility(session)}
    eligible_games = [slug for slug in selected if elig_map.get(slug)]
    if not eligible_games:
        raise DomainRuleError("No eligible games available for the current players.")

    mode = session.rotation_mode
    prev_game = session.current_game_slug

    if mode == "single" or len(eligible_games) == 1:
        return eligible_games[0]

    if mode == "sequential":
        if prev_game in eligible_games:
            idx = (eligible_games.index(prev_game) + 1) % len(eligible_games)
            return eligible_games[idx]
        return eligible_games[0]

    if mode == "manual":
        requested = (session.configuration or {}).get("next_game_override")
        if requested in eligible_games:
            return requested
        return eligible_games[0]

    alternatives = [g for g in eligible_games if g != prev_game] or eligible_games
    if mode == "weighted":
        weights_cfg = (session.configuration or {}).get("game_weights") or {}
        weights = [max(1, int(weights_cfg.get(g, 1))) for g in alternatives]
        return rng.choices(alternatives, weights=weights, k=1)[0]

    # random (avoids immediate repeat when alternatives exist)
    return rng.choice(alternatives)


def _mood_labels(moods: list[str]) -> str:
    return ", ".join(str(MOOD_DEFINITIONS.get(m, {}).get("label", m.title())) for m in moods)


def _no_prompt_message(session: GameSession, game_slug: str) -> str:
    """Say which choice ran out, so the table knows what to change. Never substitute another mood."""
    game = game_slug.replace("_", " ").title()
    if session.rotation_mode not in {"single", "manual"} and len((session.configuration or {}).get("selected_games") or []) > 1:
        game = "any of the chosen games"
    moods = list(session.selected_moods or [])
    if session.mood_mode == "surprise" or not moods:
        return f"No unused {game} cards are left for this group. Pick another game."
    if session.mood_mode == "single":
        moods = moods[:1]
    return f"No unused {_mood_labels(moods)} cards are left for {game} in this group. Change the mood or pick another game."


def _rotation_order(session: GameSession, game_slug: str, rng: random.Random) -> list[str]:
    """The game to play, then the others to try if it has nothing left in the chosen moods (mixed play only)."""
    selected = list((session.configuration or {}).get("selected_games") or [])
    if session.rotation_mode in {"single", "manual"} or len(selected) < 2:
        return [game_slug]
    eligible = {g["slug"] for g in validate_session_eligibility(session) if g["eligible"]}
    after = selected[selected.index(game_slug) + 1:] + selected[:selected.index(game_slug)] \
        if game_slug in selected else selected
    others = [slug for slug in after if slug in eligible and slug != game_slug]
    if session.rotation_mode != "sequential":
        rng.shuffle(others)
    return [game_slug, *others]


def _refuse_adult_only(requested: list, allowed: list[str]) -> None:
    """A chosen mood is never swapped for another: if none of them may be played, say so."""
    if requested and not allowed:
        names = _mood_labels(MoodOrchestrationEngine.normalize_mood_list(list(requested), maturity_mode="adult"))
        raise DomainRuleError(f"{names or 'That mood'} is for adults only. Choose another mood for this group.")


def _choose_active_player(session: GameSession, game_slug: str, rng: random.Random) -> SessionPlayer | None:
    engine = get_engine(game_slug)
    if engine.is_group_round:
        return None
    players = list(session.players.filter(is_active=True).order_by("seat_order"))
    if not players:
        return None

    last_round = session.rounds.order_by("-round_number").first()
    last_active_id = str(last_round.active_player_id) if last_round and last_round.active_player_id else None

    min_turns = min(p.turn_count for p in players)
    least_served = [p for p in players if p.turn_count == min_turns]
    if len(players) > 1 and last_active_id:
        non_repeat = [p for p in least_served if str(p.id) != last_active_id]
        if non_repeat:
            least_served = non_repeat
    return rng.choice(least_served)


def _bind_prompt_for_round(
    session: GameSession,
    game_slug: str,
    active_sp: SessionPlayer | None,
    prompt_kind: str | None = None,
    rng: random.Random | None = None,
    record: bool = True,
) -> tuple[QuestionTemplate | None, SessionPlayer | None, dict]:
    profiles = session_profiles(session)
    active_profile = None
    if active_sp:
        active_profile = next(
            (p for p in profiles if str(p.id) == str(active_sp.source_profile_id or active_sp.id)),
            profiles[0] if profiles else None,
        )

    retrieval = QuestionRetrievalEngine(session)
    picked = retrieval.select_next_prompt(
        game_id=game_slug,
        prompt_kind=prompt_kind,
        active_player=active_profile,
        rng=rng,
    )

    if not picked:
        return None, None, {
            "prompt_text": _no_prompt_message(session, game_slug),
            "options": [],
            "fallback": True,
            "pool_exhausted": True,
        }

    if not record:
        return picked.template, None, {}
    retrieval.record_exposure(picked, active_player=active_profile)

    # Update recent topic/intensity diversity trackers
    topics = list(picked.template.topic_tags or [])
    if topics:
        recent_t = (list(session.recent_topics or []) + [str(t).lower() for t in topics])[-6:]
        session.recent_topics = recent_t
        session.save(update_fields=["recent_topics"])

    target_sp = None
    if picked.target_player:
        target_sp = session.players.filter(
            source_profile_id=picked.target_player.id
        ).first()

    mood_meta = MOOD_DEFINITIONS.get(picked.selected_mood, {})
    opt_schema = picked.template.option_schema or {}
    cvc_meta = parse_couple_vs_couple_meta(
        picked.rendered_text,
        targeting_type=picked.targeting_type,
        stored_meta=opt_schema.get("cvc_meta") if isinstance(opt_schema, dict) else None,
        vars_map=picked.targeting_variables,
    )
    payload = {
        "template_id": str(picked.template.id),
        "prompt_kind": picked.template.prompt_kind,
        "prompt_text": cvc_meta["instructions"] if cvc_meta and cvc_meta.get("instructions") else picked.rendered_text,
        "raw_prompt_text": picked.rendered_text,
        "secondary_text": picked.secondary_text,
        "options": picked.options,
        "timer_hint_seconds": picked.template.timer_hint_seconds,
        "coordination_mode": str(
            opt_schema.get("coordination_mode")
            or (
                "table_coordinated"
                if picked.targeting_type in {"MULTI_PAIR", "COUPLE_VS_COUPLE", "TEAM", "SUBGROUP"}
                else "engine_tracked"
            )
        ),
        "cvc_meta": cvc_meta,
        "maturity_bucket": picked.template.maturity_bucket,
        "targeting_type": picked.targeting_type,
        "physical_contact_type": picked.template.physical_contact_type,
        "optional_contact_notice": picked.optional_contact_notice,
        "relationship_badge": picked.relationship_badge,
        "selected_mood": picked.selected_mood,
        "mood_label": str(mood_meta.get("label", picked.selected_mood.title())),
        "is_surprise_round": picked.is_surprise_round,
        "surprise_event": picked.surprise_event,
    }
    return picked.template, target_sp, payload


def create_next_round(session: GameSession) -> GameRound:
    seed_val = f"{session.random_seed}:{session.current_round_number + 1}"
    rng = random.Random(seed_val)

    players = list(session.players.filter(is_active=True).order_by("seat_order"))
    ctx = EngineContext(
        players=[str(p.id) for p in players],
        maturity_mode=session.maturity_mode,
        device_mode=session.device_mode,
        configuration=session.configuration or {},
    )

    def deal(slug: str):
        engine = get_engine(slug)
        engine_state = (session.engine_state or {}).get(slug) or engine.initialize(ctx)
        active_sp = _choose_active_player(session, slug, rng)
        if slug != "truth_or_dare":
            template, target_sp, payload = _bind_prompt_for_round(session, slug, active_sp, rng=rng)
            return slug, engine, engine_state, active_sp, template is not None, template, target_sp, payload
        # The card is drawn once the player picks Truth or Dare. Drawing one now would use it up unseen,
        # so only look when another game could take this turn instead.
        available = len(order) == 1 or _bind_prompt_for_round(
            session, slug, active_sp, prompt_kind="truth", rng=rng, record=False
        )[0] is not None
        return slug, engine, engine_state, active_sp, available, None, None, {}

    # A game with nothing left in the chosen moods is passed over; if none has anything, the first one says so.
    order = _rotation_order(session, _choose_next_game(session, rng), rng)
    first = None
    for slug in order:
        dealt = deal(slug)
        first = first or dealt
        if dealt[4]:
            break
    else:
        dealt = first
    game_slug, engine, engine_state, active_sp, _available, template, target_sp, prompt_payload = dealt
    round_state = engine.create_round(
        engine_state,
        active_player_id=str(active_sp.id) if active_sp else None,
        target_player_id=str(target_sp.id) if target_sp else None,
        prompt_payload=prompt_payload,
    )

    if active_sp and not engine.is_group_round:
        SessionPlayer.objects.filter(pk=active_sp.pk).update(turn_count=F("turn_count") + 1)
    if target_sp:
        SessionPlayer.objects.filter(pk=target_sp.pk).update(targeted_count=F("targeted_count") + 1)

    next_number = session.current_round_number + 1
    round_obj = GameRound.objects.create(
        session=session,
        round_number=next_number,
        game_slug=game_slug,
        status=round_state.status,
        template=template,
        active_player=active_sp,
        target_player=target_sp,
        rendered_payload=prompt_payload,
        public_state=round_state.public_state,
        private_state=round_state.private_state,
    )

    all_engine_states = dict(session.engine_state or {})
    all_engine_states[game_slug] = engine_state
    session.engine_state = all_engine_states
    session.current_round_number = next_number
    session.current_game_slug = game_slug
    session.state_revision += 1
    session.save(
        update_fields=[
            "engine_state",
            "current_round_number",
            "current_game_slug",
            "state_revision",
            "updated_at",
        ]
    )
    return round_obj


@transaction.atomic
def create_session_draft(owner, validated_data: dict) -> GameSession:
    player_ids = validated_data.get("player_ids", [])
    guest_names = validated_data.get("guest_names", [])
    profiles = list(
        PlayerProfile.objects.filter(owner=owner, id__in=player_ids, is_archived=False)
    )
    if len(profiles) != len(set(player_ids)):
        raise DomainRuleError("One or more selected players do not belong to your workspace.")

    profile_map = {str(p.id): p for p in profiles}
    ordered_profiles = [profile_map[str(pid)] for pid in dict.fromkeys(player_ids)]

    requested_mode = validated_data.get("maturity_mode", MaturityBucket.NORMAL)
    effective_mode = cap_maturity(requested_mode, ordered_profiles)
    if guest_names:
        # Ad-hoc guests without age verification cap mode to normal
        effective_mode = MaturityBucket.NORMAL

    selected_games = validated_data.get("selected_games") or ["truth_or_dare"]
    config = dict(validated_data.get("configuration") or {})
    config["selected_games"] = selected_games

    mood_mode = validated_data.get("mood_mode") or ("surprise" if config.get("mood_mode") == "surprise" else "single")
    raw_moods = (
        validated_data.get("selected_moods")
        or validated_data.get("moods")
        or config.get("moods")
        or ["funny"]
    )
    selected_moods = MoodOrchestrationEngine.normalize_mood_list(
        list(raw_moods), maturity_mode=effective_mode
    )
    if mood_mode != "surprise":
        _refuse_adult_only(list(raw_moods), selected_moods)
    if not selected_moods and mood_mode != "surprise":
        selected_moods = ["funny"]
    if mood_mode == "single" and len(selected_moods) > 1:
        selected_moods = [selected_moods[0]]
    config["moods"] = selected_moods
    config["mood_mode"] = mood_mode
    if "max_intensity" in validated_data:
        config["max_intensity"] = validated_data["max_intensity"]

    session = GameSession.objects.create(
        owner=owner,
        saved_group_id=validated_data.get("saved_group_id"),
        status=SessionStatus.DRAFT,
        device_mode=validated_data.get("device_mode", "pass_the_phone"),
        maturity_mode=effective_mode,
        locale="en",
        rotation_mode=validated_data.get("rotation_mode", "single"),
        round_limit=validated_data.get("round_limit"),
        mood_mode=mood_mode,
        selected_moods=selected_moods,
        random_seed=uuid.uuid4().hex[:16],
        configuration=config,
    )

    seat = 0
    for prof in ordered_profiles:
        SessionPlayer.objects.create(
            session=session,
            source_profile=prof,
            display_name=prof.display_name,
            age_snapshot=prof.age,
            age_band_snapshot=prof.age_band,
            adult_confirmed=prof.adult_verified,
            comfort_boundaries_snapshot=prof.comfort_boundaries,
            seat_order=seat,
        )
        seat += 1

    for gname in guest_names:
        cleaned = str(gname).strip()
        if cleaned:
            SessionPlayer.objects.create(
                session=session,
                display_name=cleaned[:60],
                age_band_snapshot="unknown",
                adult_confirmed=False,
                seat_order=seat,
            )
            seat += 1

    return session


@transaction.atomic
def start_session(session: GameSession) -> GameSession:
    if session.status not in {SessionStatus.DRAFT, SessionStatus.READY}:
        raise DomainRuleError("Session has already started or completed.")

    profiles = session_profiles(session)
    if len(profiles) < 2:
        raise DomainRuleError("At least 2 players are required to start a session.")

    session.maturity_mode = cap_maturity(session.maturity_mode, profiles)
    session.status = SessionStatus.ACTIVE
    session.started_at = timezone.now()
    session.save(update_fields=["maturity_mode", "status", "started_at", "updated_at"])

    AnalyticsEvent.objects.create(
        event_type="session_started",
        game_slug=(session.configuration or {}).get("selected_games", [""])[0],
        maturity_mode=session.maturity_mode,
    )
    create_next_round(session)
    broadcast_room_event(session, "round_presented")
    return session


@transaction.atomic
def apply_round_action(
    session: GameSession,
    *,
    action_type: str,
    actor_id: str | None,
    payload: dict,
    expected_revision: int | None,
    idempotency_key: str | None,
) -> GameSession:
    session = GameSession.objects.select_for_update().get(pk=session.pk)

    if session.status != SessionStatus.ACTIVE:
        raise DomainRuleError("Session is not active.")

    current_round = session.rounds.order_by("-round_number").first()
    if not current_round:
        raise DomainRuleError("No active round found.")

    if idempotency_key:
        existing = RoundAction.objects.filter(
            round__session=session, idempotency_key=idempotency_key
        ).first()
        if existing:
            return session

    if expected_revision is not None and expected_revision != session.state_revision:
        raise RevisionConflictError()

    engine = get_engine(current_round.game_slug)
    round_state = RoundState(
        game_slug=current_round.game_slug,
        status=current_round.status,
        active_player_id=str(current_round.active_player_id) if current_round.active_player_id else None,
        target_player_id=str(current_round.target_player_id) if current_round.target_player_id else None,
        public_state=dict(current_round.public_state or {}),
        private_state=dict(current_round.private_state or {}),
        score_deltas={},
    )

    try:
        transition = engine.apply_action(
            round_state,
            RoundActionInput(action_type=action_type, actor_id=actor_id, payload=payload or {}),
        )
    except ValueError as exc:
        raise DomainRuleError(str(exc))

    updated_rs = transition.round_state

    # Bind dynamic prompt if requested (Truth or Dare choose_kind, Rapid Fire / Hot Seat next item)
    if updated_rs.needs_prompt_kind or updated_rs.needs_next_prompt:
        tmpl, target_sp, prompt_payload = _bind_prompt_for_round(
            session,
            current_round.game_slug,
            current_round.active_player,
            prompt_kind=updated_rs.needs_prompt_kind,
            rng=random.Random(f"{session.random_seed}:{current_round.round_number}:{session.state_revision}"),
        )
        current_round.template = tmpl
        current_round.target_player = target_sp
        if target_sp:
            SessionPlayer.objects.filter(pk=target_sp.pk).update(targeted_count=F("targeted_count") + 1)
        current_round.rendered_payload = prompt_payload
        updated_rs.public_state["prompt"] = prompt_payload

    if action_type == "start_timer":
        secs = int(updated_rs.public_state.get("timer_seconds") or 30)
        current_round.deadline_at = timezone.now() + timedelta(seconds=secs)

    for sp_id, delta in updated_rs.score_deltas.items():
        if delta:
            SessionPlayer.objects.filter(session=session, id=sp_id).update(
                score=F("score") + delta
            )

    if action_type == "skip" and current_round.template_id:
        QuestionTemplate.objects.filter(pk=current_round.template_id).update(
            skip_count=F("skip_count") + 1
        )

    current_round.status = updated_rs.status
    current_round.public_state = updated_rs.public_state
    current_round.private_state = updated_rs.private_state
    if transition.finished:
        current_round.completed_at = timezone.now()
    current_round.save()

    seq = current_round.actions.count() + 1
    RoundAction.objects.create(
        round=current_round,
        # A room guest who matched no session player acts under their participant id.
        session_player_id=(
            actor_id if actor_id and session.players.filter(id=actor_id).exists() else None
        ),
        action_type=action_type,
        payload=payload or {},
        idempotency_key=idempotency_key or uuid.uuid4().hex,
        sequence_number=seq,
    )

    if transition.finished:
        # Strip private_state on round finish to avoid retaining private confessions
        current_round.private_state = {}
        current_round.save(update_fields=["private_state"])

        all_states = dict(session.engine_state or {})
        eng_state = all_states.get(current_round.game_slug) or {}
        all_states[current_round.game_slug] = engine.complete_round(eng_state, updated_rs)
        session.engine_state = all_states
        session.save(update_fields=["engine_state"])

        if session.round_limit and session.current_round_number >= session.round_limit:
            session.status = SessionStatus.COMPLETED
            session.completed_at = timezone.now()
            session.state_revision += 1
            session.save(update_fields=["status", "completed_at", "state_revision", "updated_at"])
            broadcast_room_event(session, "session_completed")
        else:
            create_next_round(session)
            broadcast_room_event(session, "round_presented")
    else:
        session.state_revision += 1
        session.save(update_fields=["state_revision", "updated_at"])
        ev = "round_revealed" if updated_rs.status == "REVEAL" else "vote_progress"
        broadcast_room_event(session, ev)

    return GameSession.objects.get(pk=session.pk)


@transaction.atomic
def pause_session(session: GameSession) -> GameSession:
    if session.status != SessionStatus.ACTIVE:
        raise DomainRuleError("Only active sessions can be paused.")
    session.status = SessionStatus.PAUSED
    session.state_revision += 1
    session.save(update_fields=["status", "state_revision", "updated_at"])
    broadcast_room_event(session, "session_paused")
    return session


@transaction.atomic
def resume_session(session: GameSession) -> GameSession:
    if session.status != SessionStatus.PAUSED:
        raise DomainRuleError("Only paused sessions can be resumed.")

    # Re-sync snapshots from live profiles and re-enforce most restrictive safety ceiling
    for sp in session.players.select_related("source_profile").all():
        if sp.source_profile:
            sp.age_snapshot = sp.source_profile.age
            sp.age_band_snapshot = sp.source_profile.age_band
            sp.adult_confirmed = sp.source_profile.adult_verified
            sp.comfort_boundaries_snapshot = sp.source_profile.comfort_boundaries
            sp.save(
                update_fields=[
                    "age_snapshot",
                    "age_band_snapshot",
                    "adult_confirmed",
                    "comfort_boundaries_snapshot",
                ]
            )
    profiles = session_profiles(session)
    session.maturity_mode = cap_maturity(session.maturity_mode, profiles)
    invalidate_session_pools(str(session.id))
    session.status = SessionStatus.ACTIVE
    session.state_revision += 1
    session.save(update_fields=["maturity_mode", "status", "state_revision", "updated_at"])
    broadcast_room_event(session, "snapshot")
    return session


@transaction.atomic
def decline_current_round(
    session: GameSession,
    *,
    expected_revision: int | None = None,
    idempotency_key: str | None = None,
) -> GameSession:
    """Discreetly decline a challenge/contact type without penalty or exposing whose boundary triggered."""
    session = GameSession.objects.select_for_update().get(pk=session.pk)
    if session.status != SessionStatus.ACTIVE:
        raise DomainRuleError("Session is not active.")
    current_round = session.rounds.order_by("-round_number").first()
    if current_round and current_round.template_id:
        declined_ids = set(str(x) for x in (session.declined_template_ids or []))
        declined_ids.add(str(current_round.template_id))
        session.declined_template_ids = list(declined_ids)
        if current_round.template and current_round.template.physical_contact_type != "none":
            declined_contacts = set(str(x) for x in (session.declined_contact_types or []))
            declined_contacts.add(current_round.template.physical_contact_type)
            session.declined_contact_types = list(declined_contacts)
        QuestionTemplate.objects.filter(pk=current_round.template_id).update(
            decline_count=F("decline_count") + 1
        )
        session.save(update_fields=["declined_template_ids", "declined_contact_types"])
        invalidate_session_pools(str(session.id))

    return apply_round_action(
        session,
        action_type="skip",
        actor_id=None,
        payload={"declined": True},
        expected_revision=expected_revision,
        idempotency_key=idempotency_key,
    )


@transaction.atomic
def add_player_to_session(session: GameSession, *, player_id: str) -> GameSession:
    """Add player dynamically; immediately downgrades maturity mode if a minor/unverified player joins."""
    session = GameSession.objects.select_for_update().get(pk=session.pk)
    profile = PlayerProfile.objects.filter(owner=session.owner, id=player_id, is_archived=False).first()
    if not profile:
        raise DomainRuleError("Player not found in workspace.")
    if session.players.filter(source_profile=profile, is_active=True).exists():
        return session

    seat = session.players.count()
    SessionPlayer.objects.create(
        session=session,
        source_profile=profile,
        display_name=profile.display_name,
        age_snapshot=profile.age,
        age_band_snapshot=profile.age_band,
        adult_confirmed=profile.adult_verified,
        comfort_boundaries_snapshot=profile.comfort_boundaries,
        seat_order=seat,
    )
    profiles = session_profiles(session)
    new_mode = cap_maturity(session.maturity_mode, profiles)
    session.maturity_mode = new_mode
    session.state_revision += 1
    session.save(update_fields=["maturity_mode", "state_revision", "updated_at"])
    invalidate_session_pools(str(session.id))

    # If session downgraded away from adult during an active adult round, immediately skip current adult round
    current_round = session.rounds.order_by("-round_number").first()
    if (
        session.status == SessionStatus.ACTIVE
        and current_round
        and current_round.template
        and current_round.template.maturity_bucket == MaturityBucket.ADULT
        and new_mode != MaturityBucket.ADULT
    ):
        return apply_round_action(
            session,
            action_type="skip",
            actor_id=None,
            payload={"safety_downgrade": True},
            expected_revision=session.state_revision,
            idempotency_key=uuid.uuid4().hex,
        )
    return session


@transaction.atomic
def sync_offline_session(owner, data: dict) -> tuple[GameSession, bool]:
    """Idempotently sync a completed offline classic session into server history & exposures."""
    client_session_id = str(data.get("client_session_id", "")).strip()
    if not client_session_id or len(client_session_id) > 96:
        raise DomainRuleError("Valid client_session_id is required for offline sync.")

    existing = GameSession.objects.filter(
        owner=owner, client_session_id=client_session_id
    ).first()
    if existing:
        return existing, False

    maturity_mode = data.get("maturity_mode", MaturityBucket.NORMAL)
    if maturity_mode not in {MaturityBucket.NORMAL, MaturityBucket.TEEN}:
        # Offline classic mode never permits adult content sync without live verification
        maturity_mode = MaturityBucket.NORMAL

    valid_slugs = {g["slug"] for g in list_game_definitions()}
    raw_games = data.get("selected_games") or ["truth_or_dare"]
    selected_games = [g for g in raw_games if g in valid_slugs]
    if not selected_games:
        raise DomainRuleError("At least one valid registered game is required.")

    players_data = (data.get("players") or [])[:20]
    rounds_data = (data.get("rounds") or [])[:200]
    if len(players_data) < 2:
        raise DomainRuleError("Offline session sync requires at least 2 players.")

    session = GameSession.objects.create(
        owner=owner,
        client_session_id=client_session_id,
        status=SessionStatus.COMPLETED,
        device_mode="pass_the_phone",
        maturity_mode=maturity_mode,
        locale="en",
        rotation_mode="single",
        current_round_number=len(rounds_data),
        configuration={"selected_games": selected_games, "offline_synced": True},
        started_at=timezone.now(),
        completed_at=timezone.now(),
    )

    for idx, p in enumerate(players_data):
        score_val = max(0, min(1000, int(p.get("score", 0))))
        SessionPlayer.objects.create(
            session=session,
            display_name=str(p.get("display_name", f"Player {idx+1}"))[:60],
            age_band_snapshot="unknown",
            adult_confirmed=False,
            score=score_val,
            seat_order=idx,
        )

    for idx, r in enumerate(rounds_data):
        game_slug = str(r.get("game_slug", selected_games[0]))
        if game_slug not in valid_slugs:
            raise DomainRuleError(f"Invalid game_slug in offline sync: {game_slug}")
        tpl = None
        tid = r.get("template_id")
        if tid:
            tpl = QuestionTemplate.objects.filter(
                id=tid,
                review_status="approved",
                is_synthetic=False,
                maturity_bucket__in=[MaturityBucket.NORMAL, MaturityBucket.TEEN],
            ).first()
            if not tpl:
                raise DomainRuleError("Offline sync referenced an ineligible or unapproved template.")
        r_num = max(1, min(200, int(r.get("round_number", idx + 1))))
        r_status = str(r.get("status", "COMPLETED"))
        if r_status not in {"COMPLETED", "SKIPPED"}:
            r_status = "COMPLETED"
        GameRound.objects.create(
            session=session,
            round_number=r_num,
            game_slug=game_slug,
            status=r_status,
            template=tpl,
            completed_at=timezone.now(),
        )
        if tpl:
            QuestionExposure.objects.get_or_create(
                session=session,
                template=tpl,
                defaults={"cluster_id": tpl.semantic_cluster_id or ""},
            )

    return session, True


@transaction.atomic
def finish_session(session: GameSession) -> GameSession:
    if session.status in {SessionStatus.COMPLETED, SessionStatus.ABANDONED}:
        return session
    session.rounds.update(private_state={})
    session.status = SessionStatus.COMPLETED
    session.completed_at = timezone.now()
    session.state_revision += 1
    session.save(update_fields=["status", "completed_at", "state_revision", "updated_at"])
    AnalyticsEvent.objects.create(
        event_type="session_completed",
        game_slug=session.current_game_slug or "",
        maturity_mode=session.maturity_mode,
        metadata={"rounds": session.current_round_number},
    )
    broadcast_room_event(session, "session_completed")
    return session


@transaction.atomic
def update_session_moods(
    session: GameSession,
    *,
    mood_mode: str | None = None,
    selected_moods: list[str] | None = None,
) -> GameSession:
    """Update active/draft mood preferences mid-session without resetting QuestionExposure."""
    session = GameSession.objects.select_for_update().get(pk=session.pk)
    if session.status in {SessionStatus.COMPLETED, SessionStatus.ABANDONED}:
        raise DomainRuleError("Completed or abandoned sessions cannot update moods.")

    new_mode = mood_mode or session.mood_mode or "single"
    if new_mode not in {"single", "mix", "surprise"}:
        raise DomainRuleError("mood_mode must be 'single', 'mix', or 'surprise'.")

    raw_moods = selected_moods if selected_moods is not None else list(session.selected_moods or [])
    normalized = MoodOrchestrationEngine.normalize_mood_list(
        list(raw_moods), maturity_mode=session.maturity_mode
    )
    if new_mode != "surprise":
        _refuse_adult_only(list(raw_moods), normalized)
    if new_mode == "single":
        normalized = [normalized[0]] if normalized else ["funny"]
    elif new_mode == "mix" and not normalized:
        normalized = ["funny"]

    cfg = dict(session.configuration or {})
    cfg["moods"] = normalized
    cfg["mood_mode"] = new_mode

    session.mood_mode = new_mode
    session.selected_moods = normalized
    session.configuration = cfg
    session.state_revision += 1
    session.save(
        update_fields=["mood_mode", "selected_moods", "configuration", "state_revision", "updated_at"]
    )
    # Invalidate candidate pools so newly removed moods are respected immediately;
    # QuestionExposure table & cache stay completely intact!
    invalidate_session_pools(str(session.id), list(cfg.get("selected_games") or []))
    broadcast_room_event(session, "snapshot")
    return session


@transaction.atomic
def replay_session(session: GameSession) -> GameSession:
    profiles = session_profiles(session)
    source_ids = [str(sp.source_profile_id) for sp in session.players.all() if sp.source_profile_id]
    guest_names = [sp.display_name for sp in session.players.all() if not sp.source_profile_id]
    return create_session_draft(
        session.owner,
        {
            "saved_group_id": session.saved_group_id,
            "player_ids": source_ids,
            "guest_names": guest_names,
            "device_mode": session.device_mode,
            "maturity_mode": cap_maturity(session.maturity_mode, profiles),
            "rotation_mode": session.rotation_mode,
            "round_limit": session.round_limit,
            "mood_mode": session.mood_mode,
            "selected_moods": session.selected_moods,
            "selected_games": (session.configuration or {}).get("selected_games", ["truth_or_dare"]),
            "configuration": session.configuration,
        },
    )
