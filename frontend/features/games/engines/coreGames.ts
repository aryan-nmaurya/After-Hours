import {
  addScore,
  BaseOfflineGameEngine,
  EngineState,
  escapeUserText,
  RoundActionInput,
  RoundState,
  RoundTransitionResult,
} from "@/features/games/engines/base";

export class TruthOrDareOfflineEngine extends BaseOfflineGameEngine {
  slug = "truth_or_dare";
  name = "Truth or Dare";
  tagline = "Bold confessions or fearless dares tailored to who's in the room.";
  description = "Pick Truth or Dare on your turn, bind a relationship-safe prompt, and complete or skip freely.";
  accentColor = "#EC4899";

  override createRound(
    _engineState: EngineState,
    opts: { activePlayerId: string | null; targetPlayerId: string | null; promptPayload?: Record<string, unknown> }
  ): RoundState {
    return {
      game_slug: this.slug,
      status: "SELECTING",
      active_player_id: opts.activePlayerId,
      target_player_id: opts.targetPlayerId,
      public_state: { chosen_kind: null, prompt: opts.promptPayload || {} },
      private_state: {},
      score_deltas: {},
    };
  }

  override allowedActions(roundState: RoundState): string[] {
    if (roundState.status === "SELECTING") return ["choose_kind", "skip"];
    if (roundState.status === "PRESENTED") return ["complete", "skip"];
    return [];
  }

  override applyAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    if (roundState.status === "COMPLETED" || roundState.status === "SKIPPED") {
      throw new Error("Round is already finished.");
    }
    if (action.action_type === "skip") {
      roundState.status = "SKIPPED";
      return { round_state: roundState, finished: true };
    }
    if (action.action_type === "choose_kind") {
      const kind = String(action.payload?.kind || "").toLowerCase();
      if (kind !== "truth" && kind !== "dare") throw new Error("kind must be truth or dare.");
      roundState.public_state.chosen_kind = kind;
      roundState.needs_prompt_kind = kind;
      roundState.status = "PRESENTED";
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "complete") {
      if (roundState.status !== "PRESENTED") throw new Error("Choose Truth or Dare first.");
      addScore(roundState, roundState.active_player_id, 1);
      roundState.status = "COMPLETED";
      return { round_state: roundState, finished: true };
    }
    throw new Error(`Unsupported action '${action.action_type}'`);
  }
}

export class NeverHaveIEverOfflineEngine extends BaseOfflineGameEngine {
  slug = "never_have_i_ever";
  name = "Never Have I Ever";
  tagline = "Shared confessions with zero forced spotlight.";
  description = "React aloud or privately with Have, Never, or Pass—only group totals are ever revealed.";
  isGroupRound = true;
  accentColor = "#14B8A6";

  override createRound(
    _engineState: EngineState,
    opts: { activePlayerId: string | null; targetPlayerId: string | null; promptPayload?: Record<string, unknown> }
  ): RoundState {
    return {
      game_slug: this.slug,
      status: "PRESENTED",
      active_player_id: null,
      target_player_id: null,
      public_state: { prompt: opts.promptPayload || {}, response_count: 0 },
      private_state: { responses: {} as Record<string, string> },
      score_deltas: {},
    };
  }

  override allowedActions(roundState: RoundState): string[] {
    if (roundState.status === "PRESENTED" || roundState.status === "COLLECTING") {
      return ["submit_response", "reveal", "complete", "skip"];
    }
    if (roundState.status === "REVEAL") return ["complete", "skip"];
    return [];
  }

  protected override handleAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    const responses = (roundState.private_state.responses || {}) as Record<string, string>;
    if (action.action_type === "submit_response") {
      const choice = String(action.payload?.choice || "").toLowerCase();
      if (!["have", "never", "pass"].includes(choice)) throw new Error("Invalid choice.");
      responses[action.actor_id || "guest"] = choice;
      roundState.private_state.responses = responses;
      roundState.public_state.response_count = Object.keys(responses).length;
      roundState.status = "COLLECTING";
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "reveal") {
      const vals = Object.values(responses);
      roundState.public_state.have_count = vals.filter((v) => v === "have").length;
      roundState.public_state.never_count = vals.filter((v) => v === "never").length;
      roundState.public_state.pass_count = vals.filter((v) => v === "pass").length;
      roundState.status = "REVEAL";
      return { round_state: roundState, finished: false };
    }
    return super.handleAction(roundState, action);
  }
}

export class MostLikelyToOfflineEngine extends BaseOfflineGameEngine {
  slug = "most_likely_to";
  name = "Most Likely To";
  tagline = "Point fingers, vote secretly, and reveal the crowd favorite.";
  description = "Everyone nominates the friend most likely to fit the prompt; reveal the aggregate tally.";
  minPlayers = 3;
  isGroupRound = true;
  accentColor = "#F59E0B";

  override createRound(
    _engineState: EngineState,
    opts: { activePlayerId: string | null; targetPlayerId: string | null; promptPayload?: Record<string, unknown> }
  ): RoundState {
    return {
      game_slug: this.slug,
      status: "PRESENTED",
      active_player_id: null,
      target_player_id: null,
      public_state: { prompt: opts.promptPayload || {}, vote_count: 0 },
      private_state: { votes: {} as Record<string, string> },
      score_deltas: {},
    };
  }

  override allowedActions(roundState: RoundState): string[] {
    if (roundState.status === "PRESENTED" || roundState.status === "COLLECTING") {
      return ["submit_vote", "reveal", "complete", "skip"];
    }
    if (roundState.status === "REVEAL") return ["complete", "skip"];
    return [];
  }

  protected override handleAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    const votes = (roundState.private_state.votes || {}) as Record<string, string>;
    if (action.action_type === "submit_vote") {
      const target = String(action.payload?.target_player_id || "").trim();
      if (!target) throw new Error("target_player_id required");
      votes[action.actor_id || "host"] = target;
      roundState.private_state.votes = votes;
      roundState.public_state.vote_count = Object.keys(votes).length;
      roundState.status = "COLLECTING";
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "reveal") {
      const tally: Record<string, number> = {};
      for (const targetId of Object.values(votes)) {
        tally[targetId] = (tally[targetId] || 0) + 1;
      }
      const maxVotes = Math.max(0, ...Object.values(tally));
      const winners = Object.entries(tally)
        .filter(([, count]) => count === maxVotes && maxVotes > 0)
        .map(([pid]) => pid)
        .sort();
      winners.forEach((pid) => addScore(roundState, pid, 1));
      roundState.public_state.tally = tally;
      roundState.public_state.winner_ids = winners;
      roundState.status = "REVEAL";
      return { round_state: roundState, finished: false };
    }
    return super.handleAction(roundState, action);
  }
}

export class WouldYouRatherOfflineEngine extends BaseOfflineGameEngine {
  slug = "would_you_rather";
  name = "Would You Rather";
  tagline = "Impossible dilemmas that split the room.";
  description = "Pick Option A or Option B and see how the room divides.";
  isGroupRound = true;
  accentColor = "#6366F1";

  override createRound(
    _engineState: EngineState,
    opts: { activePlayerId: string | null; targetPlayerId: string | null; promptPayload?: Record<string, unknown> }
  ): RoundState {
    return {
      game_slug: this.slug,
      status: "PRESENTED",
      active_player_id: null,
      target_player_id: null,
      public_state: { prompt: opts.promptPayload || {}, vote_count: 0 },
      private_state: { choices: {} as Record<string, string> },
      score_deltas: {},
    };
  }

  override allowedActions(roundState: RoundState): string[] {
    if (roundState.status === "PRESENTED" || roundState.status === "COLLECTING") {
      return ["cast_choice", "reveal", "complete", "skip"];
    }
    if (roundState.status === "REVEAL") return ["complete", "skip"];
    return [];
  }

  protected override handleAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    const choices = (roundState.private_state.choices || {}) as Record<string, string>;
    if (action.action_type === "cast_choice") {
      const option = String(action.payload?.option || "").toUpperCase();
      if (option !== "A" && option !== "B") throw new Error("option must be A or B");
      choices[action.actor_id || "host"] = option;
      roundState.private_state.choices = choices;
      roundState.public_state.vote_count = Object.keys(choices).length;
      roundState.status = "COLLECTING";
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "reveal") {
      const vals = Object.values(choices);
      const countA = vals.filter((v) => v === "A").length;
      const countB = vals.filter((v) => v === "B").length;
      const total = countA + countB;
      roundState.public_state.count_a = countA;
      roundState.public_state.count_b = countB;
      roundState.public_state.pct_a = total ? Math.round((countA / total) * 100) : 0;
      roundState.public_state.pct_b = total ? Math.round((countB / total) * 100) : 0;
      roundState.status = "REVEAL";
      return { round_state: roundState, finished: false };
    }
    return super.handleAction(roundState, action);
  }
}

export class ThisOrThatOfflineEngine extends BaseOfflineGameEngine {
  slug = "this_or_that";
  name = "This or That";
  tagline = "Rapid-pace binary choices with zero friction.";
  description = "Snap-pick between two vibes and keep the momentum moving.";
  accentColor = "#06B6D4";

  override allowedActions(roundState: RoundState): string[] {
    return roundState.status === "PRESENTED" ? ["pick_option", "complete", "skip"] : [];
  }

  protected override handleAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    if (action.action_type === "pick_option") {
      const option = String(action.payload?.option || "").toUpperCase();
      if (option !== "A" && option !== "B") throw new Error("option must be A or B");
      roundState.public_state.chosen_option = option;
      roundState.status = "COMPLETED";
      return { round_state: roundState, finished: true };
    }
    return super.handleAction(roundState, action);
  }
}

export class RapidFireOfflineEngine extends BaseOfflineGameEngine {
  slug = "rapid_fire";
  name = "Rapid Fire";
  tagline = "Beat the clock in a high-speed question sprint.";
  description = "Answer as many prompts as you can before the timer hits zero; pass freely.";
  accentColor = "#F43F5E";

  override createRound(
    engineState: EngineState,
    opts: { activePlayerId: string | null; targetPlayerId: string | null; promptPayload?: Record<string, unknown> }
  ): RoundState {
    const hint = Number(opts.promptPayload?.timer_hint_seconds);
    const defaultSecs = Number(engineState.configuration.rapid_fire_seconds ?? 30);
    const timerSeconds = Number.isFinite(hint) && hint >= 5 && hint <= 180 ? Math.floor(hint) : defaultSecs;
    const coordinationMode = String(opts.promptPayload?.coordination_mode ?? "engine_tracked");
    return {
      game_slug: this.slug,
      status: "PRESENTED",
      active_player_id: opts.activePlayerId,
      target_player_id: opts.targetPlayerId,
      public_state: {
        prompt: opts.promptPayload || {},
        timer_seconds: timerSeconds,
        timer_started: false,
        coordination_mode: coordinationMode,
        items_answered: 0,
        items_passed: 0,
        current_item_index: 0,
      },
      private_state: {},
      score_deltas: {},
    };
  }

  override allowedActions(roundState: RoundState): string[] {
    if (roundState.status === "PRESENTED") return ["start_timer", "skip"];
    if (roundState.status === "COLLECTING") return ["answer_item", "pass_item", "finish_burst", "skip"];
    if (roundState.status === "REVEAL") return ["complete", "skip"];
    return [];
  }

  protected override handleAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    if (action.action_type === "start_timer") {
      roundState.public_state.timer_started = true;
      roundState.status = "COLLECTING";
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "answer_item") {
      roundState.public_state.items_answered = Number(roundState.public_state.items_answered || 0) + 1;
      roundState.public_state.current_item_index = Number(roundState.public_state.current_item_index || 0) + 1;
      roundState.needs_next_prompt = true;
      addScore(roundState, roundState.active_player_id, 1);
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "pass_item") {
      roundState.public_state.items_passed = Number(roundState.public_state.items_passed || 0) + 1;
      roundState.public_state.current_item_index = Number(roundState.public_state.current_item_index || 0) + 1;
      roundState.needs_next_prompt = true;
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "finish_burst") {
      roundState.needs_next_prompt = false;
      roundState.status = "REVEAL";
      return { round_state: roundState, finished: false };
    }
    return super.handleAction(roundState, action);
  }
}

export class FiveSecondRuleOfflineEngine extends BaseOfflineGameEngine {
  slug = "five_second_rule";
  name = "5 Second Rule";
  tagline = "Name 3 things in 5 seconds flat.";
  description = "Start the 5-second countdown and let the group confirm whether you nailed 3 answers.";
  accentColor = "#EAB308";

  override createRound(
    engineState: EngineState,
    opts: { activePlayerId: string | null; targetPlayerId: string | null; promptPayload?: Record<string, unknown> }
  ): RoundState {
    const hint = Number(opts.promptPayload?.timer_hint_seconds);
    const defaultSecs = Number(engineState.configuration.five_second_seconds ?? 5);
    const timerSeconds = Number.isFinite(hint) && hint >= 5 && hint <= 180 ? Math.floor(hint) : defaultSecs;
    const coordinationMode = String(opts.promptPayload?.coordination_mode ?? "engine_tracked");
    return {
      game_slug: this.slug,
      status: "PRESENTED",
      active_player_id: opts.activePlayerId,
      target_player_id: opts.targetPlayerId,
      public_state: {
        prompt: opts.promptPayload || {},
        timer_seconds: timerSeconds,
        timer_started: false,
        coordination_mode: coordinationMode,
        outcome: null,
      },
      private_state: {},
      score_deltas: {},
    };
  }

  override allowedActions(roundState: RoundState): string[] {
    if (roundState.status === "PRESENTED") return ["start_timer", "judge", "skip"];
    if (roundState.status === "COLLECTING") return ["judge", "skip"];
    if (roundState.status === "REVEAL") return ["complete", "skip"];
    return [];
  }

  protected override handleAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    if (action.action_type === "start_timer") {
      roundState.public_state.timer_started = true;
      roundState.status = "COLLECTING";
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "judge") {
      const outcome = String(action.payload?.outcome || "").toLowerCase();
      if (outcome !== "success" && outcome !== "failed") throw new Error("Invalid outcome");
      roundState.public_state.outcome = outcome;
      if (outcome === "success") addScore(roundState, roundState.active_player_id, 1);
      roundState.status = "REVEAL";
      return { round_state: roundState, finished: false };
    }
    return super.handleAction(roundState, action);
  }
}

export class HotSeatOfflineEngine extends BaseOfflineGameEngine {
  slug = "hot_seat";
  name = "Hot Seat";
  tagline = "One player, three questions, unfiltered group energy.";
  description = "Take the spotlight for a 3-prompt mini-streak; skip any card anytime.";
  accentColor = "#EC4899";

  override createRound(
    engineState: EngineState,
    opts: { activePlayerId: string | null; targetPlayerId: string | null; promptPayload?: Record<string, unknown> }
  ): RoundState {
    const total = Number(engineState.configuration.hot_seat_count ?? 3);
    return {
      game_slug: this.slug,
      status: "PRESENTED",
      active_player_id: opts.activePlayerId,
      target_player_id: opts.targetPlayerId,
      public_state: {
        prompt: opts.promptPayload || {},
        seat_prompts_total: total,
        seat_index: 0,
        answered_count: 0,
      },
      private_state: {},
      score_deltas: {},
    };
  }

  override allowedActions(roundState: RoundState): string[] {
    return roundState.status === "PRESENTED"
      ? ["answer_prompt", "skip_prompt", "finish_seat", "skip"]
      : [];
  }

  protected override handleAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    if (action.action_type === "answer_prompt" || action.action_type === "skip_prompt") {
      if (action.action_type === "answer_prompt") {
        roundState.public_state.answered_count = Number(roundState.public_state.answered_count || 0) + 1;
        addScore(roundState, roundState.active_player_id, 1);
      }
      const nextIdx = Number(roundState.public_state.seat_index || 0) + 1;
      const total = Number(roundState.public_state.seat_prompts_total || 3);
      if (nextIdx >= total) {
        roundState.needs_next_prompt = false;
        roundState.status = "COMPLETED";
        return { round_state: roundState, finished: true };
      }
      roundState.public_state.seat_index = nextIdx;
      roundState.needs_next_prompt = true;
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "finish_seat") {
      roundState.needs_next_prompt = false;
      roundState.status = "COMPLETED";
      return { round_state: roundState, finished: true };
    }
    return super.handleAction(roundState, action);
  }
}

export class WrongAnswersOnlyOfflineEngine extends BaseOfflineGameEngine {
  slug = "wrong_answers_only";
  name = "Wrong Answers Only";
  tagline = "The worse the answer, the better the round.";
  description = "Pitch the funniest blatantly wrong answer and vote for the best chaos.";
  isGroupRound = true;
  accentColor = "#10B981";

  override createRound(
    _engineState: EngineState,
    opts: { activePlayerId: string | null; targetPlayerId: string | null; promptPayload?: Record<string, unknown> }
  ): RoundState {
    return {
      game_slug: this.slug,
      status: "PRESENTED",
      active_player_id: null,
      target_player_id: null,
      public_state: { prompt: opts.promptPayload || {}, submission_count: 0 },
      private_state: { submissions: {} as Record<string, string> },
      score_deltas: {},
    };
  }

  override allowedActions(roundState: RoundState): string[] {
    if (roundState.status === "PRESENTED" || roundState.status === "COLLECTING") {
      return ["submit_answer", "reveal", "complete", "skip"];
    }
    if (roundState.status === "REVEAL") return ["pick_winner", "complete", "skip"];
    return [];
  }

  protected override handleAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    const subs = (roundState.private_state.submissions || {}) as Record<string, string>;
    if (action.action_type === "submit_answer") {
      const raw = String(action.payload?.text || "").trim();
      if (!raw) throw new Error("Answer cannot be empty");
      subs[action.actor_id || "guest"] = escapeUserText(raw.slice(0, 240));
      roundState.private_state.submissions = subs;
      roundState.public_state.submission_count = Object.keys(subs).length;
      roundState.status = "COLLECTING";
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "reveal") {
      roundState.public_state.submissions = { ...subs };
      roundState.status = "REVEAL";
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "pick_winner") {
      const winnerId = String(action.payload?.winner_id || "").trim();
      if (winnerId) {
        addScore(roundState, winnerId, 1);
        roundState.public_state.winner_id = winnerId;
      }
      roundState.status = "COMPLETED";
      return { round_state: roundState, finished: true };
    }
    return super.handleAction(roundState, action);
  }
}

export class FinishTheSentenceOfflineEngine extends BaseOfflineGameEngine {
  slug = "finish_the_sentence";
  name = "Finish the Sentence";
  tagline = "Complete the setup—sweet, chaotic, or nostalgic.";
  description = "Finish the sentence aloud or type a punchline; nothing private is stored after the round.";
  accentColor = "#A855F7";

  override applyAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    if (roundState.status === "COMPLETED" || roundState.status === "SKIPPED") {
      throw new Error("Round is already finished.");
    }
    if (action.action_type === "skip") {
      roundState.status = "SKIPPED";
      return { round_state: roundState, finished: true };
    }
    if (action.action_type === "complete") {
      const text = String(action.payload?.text || "").trim();
      if (text) roundState.public_state.completion_preview = escapeUserText(text.slice(0, 240));
      roundState.status = "COMPLETED";
      return { round_state: roundState, finished: true };
    }
    throw new Error(`Unsupported action '${action.action_type}'`);
  }
}

export class TwoTruthsAndALieOfflineEngine extends BaseOfflineGameEngine {
  slug = "two_truths_and_a_lie";
  name = "Two Truths and a Lie";
  tagline = "Three claims, one bluff—can your group spot it?";
  description = "Prompts give a theme while you invent two truths and one lie behind a privacy shield.";
  accentColor = "#D946EF";

  override createRound(
    _engineState: EngineState,
    opts: { activePlayerId: string | null; targetPlayerId: string | null; promptPayload?: Record<string, unknown> }
  ): RoundState {
    return {
      game_slug: this.slug,
      status: "SELECTING",
      active_player_id: opts.activePlayerId,
      target_player_id: opts.targetPlayerId,
      public_state: {
        prompt: opts.promptPayload || {},
        handoff_required: true,
        statements: [],
        guess_count: 0,
      },
      private_state: { lie_index: null, guesses: {} as Record<string, number> },
      score_deltas: {},
    };
  }

  override allowedActions(roundState: RoundState): string[] {
    if (roundState.status === "SELECTING") return ["submit_statements", "skip"];
    if (roundState.status === "COLLECTING") return ["submit_guess", "reveal", "skip"];
    if (roundState.status === "REVEAL") return ["complete", "skip"];
    return [];
  }

  protected override handleAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    if (action.action_type === "submit_statements") {
      const statements = action.payload?.statements;
      const lieIndex = action.payload?.lie_index;
      if (!Array.isArray(statements) || statements.length !== 3) throw new Error("3 statements required");
      const cleaned = statements.map((s) => escapeUserText(String(s).trim().slice(0, 200)));
      if (cleaned.some((s) => !s)) throw new Error("All 3 statements required");
      if (lieIndex !== 0 && lieIndex !== 1 && lieIndex !== 2) throw new Error("Invalid lie_index");
      roundState.public_state.statements = cleaned;
      roundState.public_state.handoff_required = false;
      roundState.private_state.lie_index = lieIndex;
      roundState.status = "COLLECTING";
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "submit_guess") {
      if (roundState.status !== "COLLECTING") throw new Error("Submit statements first");
      const guessIndex = action.payload?.guess_index;
      if (guessIndex !== 0 && guessIndex !== 1 && guessIndex !== 2) throw new Error("Invalid guess_index");
      const actor = action.actor_id || "guesser";
      if (actor === roundState.active_player_id) throw new Error("Storyteller cannot guess");
      const guesses = (roundState.private_state.guesses || {}) as Record<string, number>;
      guesses[actor] = guessIndex;
      roundState.private_state.guesses = guesses;
      roundState.public_state.guess_count = Object.keys(guesses).length;
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "reveal") {
      const lieIndex = roundState.private_state.lie_index as number;
      const guesses = (roundState.private_state.guesses || {}) as Record<string, number>;
      let correct = 0;
      const entries = Object.entries(guesses);
      for (const [guesserId, gIdx] of entries) {
        if (gIdx === lieIndex) {
          addScore(roundState, guesserId, 1);
          correct += 1;
        }
      }
      if (entries.length > 0 && correct < entries.length / 2) {
        addScore(roundState, roundState.active_player_id, 1);
      }
      roundState.public_state.lie_index = lieIndex;
      roundState.public_state.guesses = guesses;
      roundState.status = "REVEAL";
      return { round_state: roundState, finished: false };
    }
    return super.handleAction(roundState, action);
  }
}

export class FriendshipTestOfflineEngine extends BaseOfflineGameEngine {
  slug = "friendship_test";
  name = "Friendship Test";
  tagline = "How well do they actually know you?";
  description = "One player locks in a secret preference; everyone else guesses to score points.";
  accentColor = "#2DD4BF";

  override createRound(
    _engineState: EngineState,
    opts: { activePlayerId: string | null; targetPlayerId: string | null; promptPayload?: Record<string, unknown> }
  ): RoundState {
    return {
      game_slug: this.slug,
      status: "SELECTING",
      active_player_id: opts.activePlayerId,
      target_player_id: opts.targetPlayerId,
      public_state: {
        prompt: opts.promptPayload || {},
        handoff_required: true,
        subject_answered: false,
        guess_count: 0,
      },
      private_state: { secret_answer: null, guesses: {} as Record<string, string> },
      score_deltas: {},
    };
  }

  override allowedActions(roundState: RoundState): string[] {
    if (roundState.status === "SELECTING") return ["submit_secret_answer", "skip"];
    if (roundState.status === "COLLECTING") return ["submit_guess", "reveal", "skip"];
    if (roundState.status === "REVEAL") return ["complete", "skip"];
    return [];
  }

  protected override handleAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    if (action.action_type === "submit_secret_answer") {
      const ans = String(action.payload?.answer || "").trim();
      if (!ans) throw new Error("Secret answer required");
      roundState.private_state.secret_answer = escapeUserText(ans.slice(0, 160));
      roundState.public_state.handoff_required = false;
      roundState.public_state.subject_answered = true;
      roundState.status = "COLLECTING";
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "submit_guess") {
      if (roundState.status !== "COLLECTING") throw new Error("Subject must answer first");
      const guess = String(action.payload?.guess || "").trim();
      if (!guess) throw new Error("Guess required");
      const actor = action.actor_id || "guesser";
      if (actor === roundState.active_player_id) throw new Error("Subject cannot guess");
      const guesses = (roundState.private_state.guesses || {}) as Record<string, string>;
      guesses[actor] = escapeUserText(guess.slice(0, 160));
      roundState.private_state.guesses = guesses;
      roundState.public_state.guess_count = Object.keys(guesses).length;
      return { round_state: roundState, finished: false };
    }
    if (action.action_type === "reveal") {
      const secret = String(roundState.private_state.secret_answer || "");
      const normSecret = secret.trim().toLowerCase();
      const guesses = (roundState.private_state.guesses || {}) as Record<string, string>;
      const matched: string[] = [];
      for (const [guesserId, gVal] of Object.entries(guesses)) {
        if (String(gVal).trim().toLowerCase() === normSecret) {
          addScore(roundState, guesserId, 1);
          matched.push(guesserId);
        }
      }
      roundState.public_state.secret_answer = secret;
      roundState.public_state.guesses = guesses;
      roundState.public_state.matched_player_ids = matched;
      roundState.status = "REVEAL";
      return { round_state: roundState, finished: false };
    }
    return super.handleAction(roundState, action);
  }
}
