from __future__ import annotations

import html

from apps.games.engines.base import (
    BaseGameEngine,
    RoundState,
    RoundTransitionResult,
)


def _add_score(round_state: RoundState, player_id: str | None, delta: int = 1) -> None:
    if not player_id:
        return
    round_state.score_deltas[player_id] = round_state.score_deltas.get(player_id, 0) + delta


class TruthOrDareEngine(BaseGameEngine):
    slug = "truth_or_dare"
    name = "Truth or Dare"
    tagline = "Bold confessions or fearless dares tailored to who's in the room."
    description = "Pick Truth or Dare on your turn, bind a relationship-safe prompt, and complete or skip freely."
    accent_color = "#EC4899"

    def create_round(self, engine_state, *, active_player_id, target_player_id, prompt_payload=None):
        return RoundState(
            game_slug=self.slug,
            status="SELECTING",
            active_player_id=active_player_id,
            target_player_id=target_player_id,
            public_state={"chosen_kind": None, "prompt": prompt_payload or {}},
        )

    def allowed_actions(self, round_state, actor_id=None):
        if round_state.status == "SELECTING":
            return ["choose_kind", "skip"]
        if round_state.status == "PRESENTED":
            return ["complete", "skip"]
        return []

    def apply_action(self, round_state, action):
        if round_state.status in {"COMPLETED", "SKIPPED"}:
            raise ValueError("Round is already finished.")
        if action.action_type == "skip":
            round_state.status = "SKIPPED"
            return RoundTransitionResult(round_state=round_state, finished=True)
        if action.action_type == "choose_kind":
            kind = str(action.payload.get("kind", "")).lower()
            if kind not in {"truth", "dare"}:
                raise ValueError("kind must be 'truth' or 'dare'.")
            round_state.public_state["chosen_kind"] = kind
            round_state.needs_prompt_kind = kind
            round_state.status = "PRESENTED"
            return RoundTransitionResult(round_state=round_state, finished=False)
        if action.action_type == "complete":
            if round_state.status != "PRESENTED":
                raise ValueError("Choose Truth or Dare first.")
            _add_score(round_state, round_state.active_player_id, 1)
            round_state.status = "COMPLETED"
            return RoundTransitionResult(round_state=round_state, finished=True)
        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")


class NeverHaveIEverEngine(BaseGameEngine):
    slug = "never_have_i_ever"
    name = "Never Have I Ever"
    tagline = "Shared confessions with zero forced spotlight."
    description = "React aloud or privately with Have, Never, or Pass—only group totals are ever revealed."
    is_group_round = True
    accent_color = "#14B8A6"

    def create_round(self, engine_state, *, active_player_id, target_player_id, prompt_payload=None):
        return RoundState(
            game_slug=self.slug,
            status="PRESENTED",
            active_player_id=None,
            target_player_id=None,
            public_state={"prompt": prompt_payload or {}, "response_count": 0},
            private_state={"responses": {}},
        )

    def allowed_actions(self, round_state, actor_id=None):
        if round_state.status in {"PRESENTED", "COLLECTING"}:
            return ["submit_response", "reveal", "complete", "skip"]
        if round_state.status == "REVEAL":
            return ["complete", "skip"]
        return []

    def _handle_action(self, round_state, action):
        if action.action_type == "submit_response":
            choice = str(action.payload.get("choice", "")).lower()
            if choice not in {"have", "never", "pass"}:
                raise ValueError("choice must be have, never, or pass.")
            actor = action.actor_id or "guest"
            responses = round_state.private_state.setdefault("responses", {})
            responses[actor] = choice
            round_state.public_state["response_count"] = len(responses)
            round_state.status = "COLLECTING"
            return RoundTransitionResult(round_state=round_state, finished=False)
        if action.action_type == "reveal":
            responses = round_state.private_state.get("responses", {})
            round_state.public_state["have_count"] = sum(1 for v in responses.values() if v == "have")
            round_state.public_state["never_count"] = sum(1 for v in responses.values() if v == "never")
            round_state.public_state["pass_count"] = sum(1 for v in responses.values() if v == "pass")
            round_state.status = "REVEAL"
            return RoundTransitionResult(round_state=round_state, finished=False)
        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")


class MostLikelyToEngine(BaseGameEngine):
    slug = "most_likely_to"
    name = "Most Likely To"
    tagline = "Point fingers, vote secretly, and reveal the crowd favorite."
    description = "Everyone nominates the friend most likely to fit the prompt; reveal the aggregate tally."
    min_players = 3
    is_group_round = True
    accent_color = "#F59E0B"

    def create_round(self, engine_state, *, active_player_id, target_player_id, prompt_payload=None):
        return RoundState(
            game_slug=self.slug,
            status="PRESENTED",
            active_player_id=None,
            target_player_id=None,
            public_state={"prompt": prompt_payload or {}, "vote_count": 0},
            private_state={"votes": {}},
        )

    def allowed_actions(self, round_state, actor_id=None):
        if round_state.status in {"PRESENTED", "COLLECTING"}:
            return ["submit_vote", "reveal", "complete", "skip"]
        if round_state.status == "REVEAL":
            return ["complete", "skip"]
        return []

    def _handle_action(self, round_state, action):
        if action.action_type == "submit_vote":
            target = str(action.payload.get("target_player_id", "")).strip()
            if not target:
                raise ValueError("target_player_id is required.")
            actor = action.actor_id or "host"
            votes = round_state.private_state.setdefault("votes", {})
            votes[actor] = target
            round_state.public_state["vote_count"] = len(votes)
            round_state.status = "COLLECTING"
            return RoundTransitionResult(round_state=round_state, finished=False)
        if action.action_type == "reveal":
            votes = round_state.private_state.get("votes", {})
            tally: dict[str, int] = {}
            for target_id in votes.values():
                tally[target_id] = tally.get(target_id, 0) + 1
            max_votes = max(tally.values(), default=0)
            winners = sorted([pid for pid, count in tally.items() if count == max_votes and max_votes > 0])
            for winner_id in winners:
                _add_score(round_state, winner_id, 1)
            round_state.public_state["tally"] = tally
            round_state.public_state["winner_ids"] = winners
            round_state.status = "REVEAL"
            return RoundTransitionResult(round_state=round_state, finished=False)
        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")


class WouldYouRatherEngine(BaseGameEngine):
    slug = "would_you_rather"
    name = "Would You Rather"
    tagline = "Impossible dilemmas that split the room."
    description = "Pick Option A or Option B and see how the room divides."
    is_group_round = True
    accent_color = "#6366F1"

    def create_round(self, engine_state, *, active_player_id, target_player_id, prompt_payload=None):
        return RoundState(
            game_slug=self.slug,
            status="PRESENTED",
            active_player_id=None,
            public_state={"prompt": prompt_payload or {}, "vote_count": 0},
            private_state={"choices": {}},
        )

    def allowed_actions(self, round_state, actor_id=None):
        if round_state.status in {"PRESENTED", "COLLECTING"}:
            return ["cast_choice", "reveal", "complete", "skip"]
        if round_state.status == "REVEAL":
            return ["complete", "skip"]
        return []

    def _handle_action(self, round_state, action):
        if action.action_type == "cast_choice":
            option = str(action.payload.get("option", "")).upper()
            if option not in {"A", "B"}:
                raise ValueError("option must be 'A' or 'B'.")
            actor = action.actor_id or "host"
            choices = round_state.private_state.setdefault("choices", {})
            choices[actor] = option
            round_state.public_state["vote_count"] = len(choices)
            round_state.status = "COLLECTING"
            return RoundTransitionResult(round_state=round_state, finished=False)
        if action.action_type == "reveal":
            choices = round_state.private_state.get("choices", {})
            count_a = sum(1 for v in choices.values() if v == "A")
            count_b = sum(1 for v in choices.values() if v == "B")
            total = count_a + count_b
            round_state.public_state["count_a"] = count_a
            round_state.public_state["count_b"] = count_b
            round_state.public_state["pct_a"] = round((count_a / total) * 100) if total else 0
            round_state.public_state["pct_b"] = round((count_b / total) * 100) if total else 0
            round_state.status = "REVEAL"
            return RoundTransitionResult(round_state=round_state, finished=False)
        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")


class ThisOrThatEngine(BaseGameEngine):
    slug = "this_or_that"
    name = "This or That"
    tagline = "Rapid-pace binary choices with zero friction."
    description = "Snap-pick between two vibes and keep the momentum moving."
    accent_color = "#06B6D4"

    def allowed_actions(self, round_state, actor_id=None):
        if round_state.status == "PRESENTED":
            return ["pick_option", "complete", "skip"]
        return []

    def _handle_action(self, round_state, action):
        if action.action_type == "pick_option":
            option = str(action.payload.get("option", "")).upper()
            if option not in {"A", "B"}:
                raise ValueError("option must be 'A' or 'B'.")
            round_state.public_state["chosen_option"] = option
            round_state.status = "COMPLETED"
            return RoundTransitionResult(round_state=round_state, finished=True)
        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")


def _resolve_timer_seconds(prompt_payload: dict | None, default_seconds: int) -> int:
    hint = (prompt_payload or {}).get("timer_hint_seconds")
    try:
        if hint is not None:
            val = int(hint)
            if 5 <= val <= 180:
                return val
    except (TypeError, ValueError):
        pass
    return default_seconds


class RapidFireEngine(BaseGameEngine):
    slug = "rapid_fire"
    name = "Rapid Fire"
    tagline = "Beat the clock in a high-speed question sprint."
    description = "Answer as many prompts as you can before the timer hits zero; pass freely."
    accent_color = "#F43F5E"

    def create_round(self, engine_state, *, active_player_id, target_player_id, prompt_payload=None):
        default_secs = int(engine_state.get("configuration", {}).get("rapid_fire_seconds", 30))
        timer_seconds = _resolve_timer_seconds(prompt_payload, default_secs)
        coordination_mode = str((prompt_payload or {}).get("coordination_mode", "engine_tracked"))
        return RoundState(
            game_slug=self.slug,
            status="PRESENTED",
            active_player_id=active_player_id,
            target_player_id=target_player_id,
            public_state={
                "prompt": prompt_payload or {},
                "timer_seconds": timer_seconds,
                "timer_started": False,
                "coordination_mode": coordination_mode,
                "items_answered": 0,
                "items_passed": 0,
                "current_item_index": 0,
            },
        )

    def allowed_actions(self, round_state, actor_id=None):
        if round_state.status == "PRESENTED":
            return ["start_timer", "skip"]
        if round_state.status == "COLLECTING":
            return ["answer_item", "pass_item", "finish_burst", "skip"]
        if round_state.status == "REVEAL":
            return ["complete", "skip"]
        return []

    def _handle_action(self, round_state, action):
        if action.action_type == "start_timer":
            round_state.public_state["timer_started"] = True
            round_state.status = "COLLECTING"
            return RoundTransitionResult(round_state=round_state, finished=False)
        if action.action_type == "answer_item":
            round_state.public_state["items_answered"] += 1
            round_state.public_state["current_item_index"] += 1
            round_state.needs_next_prompt = True
            _add_score(round_state, round_state.active_player_id, 1)
            return RoundTransitionResult(round_state=round_state, finished=False)
        if action.action_type == "pass_item":
            round_state.public_state["items_passed"] += 1
            round_state.public_state["current_item_index"] += 1
            round_state.needs_next_prompt = True
            return RoundTransitionResult(round_state=round_state, finished=False)
        if action.action_type == "finish_burst":
            round_state.needs_next_prompt = False
            round_state.status = "REVEAL"
            return RoundTransitionResult(round_state=round_state, finished=False)
        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")


class FiveSecondRuleEngine(BaseGameEngine):
    slug = "five_second_rule"
    name = "5 Second Rule"
    tagline = "Name 3 things in 5 seconds flat."
    description = "Start the 5-second countdown and let the group confirm whether you nailed 3 answers."
    accent_color = "#EAB308"

    def create_round(self, engine_state, *, active_player_id, target_player_id, prompt_payload=None):
        default_secs = int(engine_state.get("configuration", {}).get("five_second_seconds", 5))
        timer_seconds = _resolve_timer_seconds(prompt_payload, default_secs)
        coordination_mode = str((prompt_payload or {}).get("coordination_mode", "engine_tracked"))
        return RoundState(
            game_slug=self.slug,
            status="PRESENTED",
            active_player_id=active_player_id,
            target_player_id=target_player_id,
            public_state={
                "prompt": prompt_payload or {},
                "timer_seconds": timer_seconds,
                "timer_started": False,
                "coordination_mode": coordination_mode,
                "outcome": None,
            },
        )

    def allowed_actions(self, round_state, actor_id=None):
        if round_state.status == "PRESENTED":
            return ["start_timer", "judge", "skip"]
        if round_state.status == "COLLECTING":
            return ["judge", "skip"]
        if round_state.status == "REVEAL":
            return ["complete", "skip"]
        return []

    def _handle_action(self, round_state, action):
        if action.action_type == "start_timer":
            round_state.public_state["timer_started"] = True
            round_state.status = "COLLECTING"
            return RoundTransitionResult(round_state=round_state, finished=False)
        if action.action_type == "judge":
            outcome = str(action.payload.get("outcome", "")).lower()
            if outcome not in {"success", "failed"}:
                raise ValueError("outcome must be 'success' or 'failed'.")
            round_state.public_state["outcome"] = outcome
            if outcome == "success":
                _add_score(round_state, round_state.active_player_id, 1)
            round_state.status = "REVEAL"
            return RoundTransitionResult(round_state=round_state, finished=False)
        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")


class HotSeatEngine(BaseGameEngine):
    slug = "hot_seat"
    name = "Hot Seat"
    tagline = "One player, three questions, unfiltered group energy."
    description = "Take the spotlight for a 3-prompt mini-streak; skip any card anytime."
    accent_color = "#EC4899"

    def create_round(self, engine_state, *, active_player_id, target_player_id, prompt_payload=None):
        total = int(engine_state.get("configuration", {}).get("hot_seat_count", 3))
        return RoundState(
            game_slug=self.slug,
            status="PRESENTED",
            active_player_id=active_player_id,
            target_player_id=target_player_id,
            public_state={
                "prompt": prompt_payload or {},
                "seat_prompts_total": total,
                "seat_index": 0,
                "answered_count": 0,
            },
        )

    def allowed_actions(self, round_state, actor_id=None):
        if round_state.status == "PRESENTED":
            return ["answer_prompt", "skip_prompt", "finish_seat", "skip"]
        return []

    def _handle_action(self, round_state, action):
        if action.action_type in {"answer_prompt", "skip_prompt"}:
            if action.action_type == "answer_prompt":
                round_state.public_state["answered_count"] += 1
                _add_score(round_state, round_state.active_player_id, 1)
            next_idx = round_state.public_state["seat_index"] + 1
            if next_idx >= round_state.public_state["seat_prompts_total"]:
                round_state.needs_next_prompt = False
                round_state.status = "COMPLETED"
                return RoundTransitionResult(round_state=round_state, finished=True)
            round_state.public_state["seat_index"] = next_idx
            round_state.needs_next_prompt = True
            return RoundTransitionResult(round_state=round_state, finished=False)
        if action.action_type == "finish_seat":
            round_state.needs_next_prompt = False
            round_state.status = "COMPLETED"
            return RoundTransitionResult(round_state=round_state, finished=True)
        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")


class WrongAnswersOnlyEngine(BaseGameEngine):
    slug = "wrong_answers_only"
    name = "Wrong Answers Only"
    tagline = "The worse the answer, the better the round."
    description = "Pitch the funniest blatantly wrong answer and vote for the best chaos."
    is_group_round = True
    accent_color = "#10B981"

    def create_round(self, engine_state, *, active_player_id, target_player_id, prompt_payload=None):
        return RoundState(
            game_slug=self.slug,
            status="PRESENTED",
            active_player_id=None,
            public_state={"prompt": prompt_payload or {}, "submission_count": 0},
            private_state={"submissions": {}},
        )

    def allowed_actions(self, round_state, actor_id=None):
        if round_state.status in {"PRESENTED", "COLLECTING"}:
            return ["submit_answer", "reveal", "complete", "skip"]
        if round_state.status == "REVEAL":
            return ["pick_winner", "complete", "skip"]
        return []

    def _handle_action(self, round_state, action):
        if action.action_type == "submit_answer":
            raw_text = str(action.payload.get("text", "")).strip()
            if not raw_text:
                raise ValueError("Answer text cannot be empty.")
            actor = action.actor_id or "guest"
            submissions = round_state.private_state.setdefault("submissions", {})
            submissions[actor] = html.escape(raw_text[:240])
            round_state.public_state["submission_count"] = len(submissions)
            round_state.status = "COLLECTING"
            return RoundTransitionResult(round_state=round_state, finished=False)
        if action.action_type == "reveal":
            round_state.public_state["submissions"] = dict(
                round_state.private_state.get("submissions", {})
            )
            round_state.status = "REVEAL"
            return RoundTransitionResult(round_state=round_state, finished=False)
        if action.action_type == "pick_winner":
            winner_id = str(action.payload.get("winner_id", "")).strip()
            if winner_id:
                _add_score(round_state, winner_id, 1)
                round_state.public_state["winner_id"] = winner_id
            round_state.status = "COMPLETED"
            return RoundTransitionResult(round_state=round_state, finished=True)
        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")


class FinishTheSentenceEngine(BaseGameEngine):
    slug = "finish_the_sentence"
    name = "Finish the Sentence"
    tagline = "Complete the setup—sweet, chaotic, or nostalgic."
    description = "Finish the sentence aloud or type a punchline; nothing private is stored after the round."
    accent_color = "#A855F7"

    def apply_action(self, round_state, action):
        if round_state.status in {"COMPLETED", "SKIPPED"}:
            raise ValueError("Round is already finished.")
        if action.action_type == "skip":
            round_state.status = "SKIPPED"
            return RoundTransitionResult(round_state=round_state, finished=True)
        if action.action_type == "complete":
            text = str(action.payload.get("text", "")).strip()
            if text:
                round_state.public_state["completion_preview"] = html.escape(text[:240])
            round_state.status = "COMPLETED"
            return RoundTransitionResult(round_state=round_state, finished=True)
        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")


class TwoTruthsAndALieEngine(BaseGameEngine):
    slug = "two_truths_and_a_lie"
    name = "Two Truths and a Lie"
    tagline = "Three claims, one bluff—can your group spot it?"
    description = "Prompts give a theme while you invent two truths and one lie behind a privacy shield."
    accent_color = "#D946EF"

    def create_round(self, engine_state, *, active_player_id, target_player_id, prompt_payload=None):
        return RoundState(
            game_slug=self.slug,
            status="SELECTING",
            active_player_id=active_player_id,
            target_player_id=target_player_id,
            public_state={
                "prompt": prompt_payload or {},
                "handoff_required": True,
                "statements": [],
                "guess_count": 0,
            },
            private_state={"lie_index": None, "guesses": {}},
        )

    def allowed_actions(self, round_state, actor_id=None):
        if round_state.status == "SELECTING":
            return ["submit_statements", "skip"]
        if round_state.status == "COLLECTING":
            return ["submit_guess", "reveal", "skip"]
        if round_state.status == "REVEAL":
            return ["complete", "skip"]
        return []

    def _handle_action(self, round_state, action):
        if action.action_type == "submit_statements":
            statements = action.payload.get("statements", [])
            lie_index = action.payload.get("lie_index")
            if not isinstance(statements, list) or len(statements) != 3:
                raise ValueError("Exactly 3 statements are required.")
            cleaned = [html.escape(str(s).strip()[:200]) for s in statements]
            if any(not s for s in cleaned):
                raise ValueError("All 3 statements must be non-empty.")
            if lie_index not in {0, 1, 2}:
                raise ValueError("lie_index must be 0, 1, or 2.")
            round_state.public_state["statements"] = cleaned
            round_state.public_state["handoff_required"] = False
            round_state.private_state["lie_index"] = lie_index
            round_state.status = "COLLECTING"
            return RoundTransitionResult(round_state=round_state, finished=False)

        if action.action_type == "submit_guess":
            if round_state.status != "COLLECTING":
                raise ValueError("Submit statements before guessing.")
            guess_index = action.payload.get("guess_index")
            if guess_index not in {0, 1, 2}:
                raise ValueError("guess_index must be 0, 1, or 2.")
            actor = action.actor_id or "guesser"
            if actor == round_state.active_player_id:
                raise ValueError("Storyteller cannot guess their own lie.")
            guesses = round_state.private_state.setdefault("guesses", {})
            guesses[actor] = guess_index
            round_state.public_state["guess_count"] = len(guesses)
            return RoundTransitionResult(round_state=round_state, finished=False)

        if action.action_type == "reveal":
            lie_index = round_state.private_state.get("lie_index")
            guesses = round_state.private_state.get("guesses", {})
            correct = 0
            for guesser_id, g_idx in guesses.items():
                if g_idx == lie_index:
                    _add_score(round_state, guesser_id, 1)
                    correct += 1
            if guesses and correct < (len(guesses) / 2):
                _add_score(round_state, round_state.active_player_id, 1)
            round_state.public_state["lie_index"] = lie_index
            round_state.public_state["guesses"] = guesses
            round_state.status = "REVEAL"
            return RoundTransitionResult(round_state=round_state, finished=False)

        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")


class FriendshipTestEngine(BaseGameEngine):
    slug = "friendship_test"
    name = "Friendship Test"
    tagline = "How well do they actually know you?"
    description = "One player locks in a secret preference; everyone else guesses to score points."
    accent_color = "#2DD4BF"

    def create_round(self, engine_state, *, active_player_id, target_player_id, prompt_payload=None):
        return RoundState(
            game_slug=self.slug,
            status="SELECTING",
            active_player_id=active_player_id,
            target_player_id=target_player_id,
            public_state={
                "prompt": prompt_payload or {},
                "handoff_required": True,
                "subject_answered": False,
                "guess_count": 0,
            },
            private_state={"secret_answer": None, "guesses": {}},
        )

    def allowed_actions(self, round_state, actor_id=None):
        if round_state.status == "SELECTING":
            return ["submit_secret_answer", "skip"]
        if round_state.status == "COLLECTING":
            return ["submit_guess", "reveal", "skip"]
        if round_state.status == "REVEAL":
            return ["complete", "skip"]
        return []

    def _handle_action(self, round_state, action):
        if action.action_type == "submit_secret_answer":
            ans = str(action.payload.get("answer", "")).strip()
            if not ans:
                raise ValueError("Secret answer cannot be empty.")
            round_state.private_state["secret_answer"] = html.escape(ans[:160])
            round_state.public_state["handoff_required"] = False
            round_state.public_state["subject_answered"] = True
            round_state.status = "COLLECTING"
            return RoundTransitionResult(round_state=round_state, finished=False)

        if action.action_type == "submit_guess":
            if round_state.status != "COLLECTING":
                raise ValueError("Subject must answer first.")
            guess = str(action.payload.get("guess", "")).strip()
            if not guess:
                raise ValueError("Guess cannot be empty.")
            actor = action.actor_id or "guesser"
            if actor == round_state.active_player_id:
                raise ValueError("Subject cannot guess on their own question.")
            guesses = round_state.private_state.setdefault("guesses", {})
            guesses[actor] = html.escape(guess[:160])
            round_state.public_state["guess_count"] = len(guesses)
            return RoundTransitionResult(round_state=round_state, finished=False)

        if action.action_type == "reveal":
            secret = round_state.private_state.get("secret_answer") or ""
            guesses = round_state.private_state.get("guesses", {})
            norm_secret = secret.strip().lower()
            matched_ids: list[str] = []
            for guesser_id, g_val in guesses.items():
                if str(g_val).strip().lower() == norm_secret:
                    _add_score(round_state, guesser_id, 1)
                    matched_ids.append(guesser_id)
            round_state.public_state["secret_answer"] = secret
            round_state.public_state["guesses"] = guesses
            round_state.public_state["matched_player_ids"] = matched_ids
            round_state.status = "REVEAL"
            return RoundTransitionResult(round_state=round_state, finished=False)

        raise ValueError(f"Unsupported action '{action.action_type}' for {self.slug}.")
