export type RoundStatus =
  | "SELECTING"
  | "PRESENTED"
  | "COLLECTING"
  | "REVEAL"
  | "COMPLETED"
  | "SKIPPED";

export interface EngineContext {
  players: string[];
  maturityMode: "normal" | "teen" | "adult";
  deviceMode: "pass_the_phone" | "multi_device" | "tv_display";
  configuration: Record<string, unknown>;
}

export interface EligibilityResult {
  eligible: boolean;
  reasons: string[];
}

export interface RoundActionInput {
  action_type: string;
  actor_id?: string | null;
  payload?: Record<string, unknown>;
}

export interface RoundState {
  game_slug: string;
  status: RoundStatus;
  active_player_id: string | null;
  target_player_id: string | null;
  public_state: Record<string, unknown>;
  private_state: Record<string, unknown>;
  score_deltas: Record<string, number>;
  needs_prompt_kind?: string | null;
  needs_next_prompt?: boolean;
}

export interface RoundTransitionResult {
  round_state: RoundState;
  finished: boolean;
}

export interface EngineState {
  game_slug: string;
  players: string[];
  configuration: Record<string, unknown>;
  rounds_played: number;
}

export function escapeUserText(raw: string): string {
  return raw
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#x27;");
}

export function addScore(roundState: RoundState, playerId: string | null, delta = 1): void {
  if (!playerId) return;
  roundState.score_deltas[playerId] = (roundState.score_deltas[playerId] || 0) + delta;
}

export abstract class BaseOfflineGameEngine {
  abstract slug: string;
  abstract name: string;
  abstract tagline: string;
  abstract description: string;
  minPlayers = 2;
  maxPlayers = 20;
  supportsOffline = true;
  supportsPassAndPlay = true;
  supportsMultiDevice = true;
  supportsAdult = true;
  isGroupRound = false;
  accentColor = "#8B5CF6";

  validate(context: EngineContext): EligibilityResult {
    const reasons: string[] = [];
    if (context.players.length < this.minPlayers) {
      reasons.push(`${this.name} requires at least ${this.minPlayers} players.`);
    }
    if (context.players.length > this.maxPlayers) {
      reasons.push(`${this.name} supports at most ${this.maxPlayers} players.`);
    }
    return { eligible: reasons.length === 0, reasons };
  }

  initialize(context: EngineContext): EngineState {
    return {
      game_slug: this.slug,
      players: [...context.players],
      configuration: { ...context.configuration },
      rounds_played: 0,
    };
  }

  createRound(
    _engineState: EngineState,
    opts: {
      activePlayerId: string | null;
      targetPlayerId: string | null;
      promptPayload?: Record<string, unknown>;
    }
  ): RoundState {
    return {
      game_slug: this.slug,
      status: "PRESENTED",
      active_player_id: this.isGroupRound ? null : opts.activePlayerId,
      target_player_id: opts.targetPlayerId,
      public_state: { prompt: opts.promptPayload || {} },
      private_state: {},
      score_deltas: {},
    };
  }

  allowedActions(roundState: RoundState): string[] {
    if (roundState.status === "COMPLETED" || roundState.status === "SKIPPED") {
      return [];
    }
    return ["complete", "skip"];
  }

  applyAction(roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    if (roundState.status === "COMPLETED" || roundState.status === "SKIPPED") {
      throw new Error("Round is already finished.");
    }
    if (action.action_type === "skip") {
      roundState.status = "SKIPPED";
      roundState.needs_next_prompt = false;
      return { round_state: roundState, finished: true };
    }
    if (action.action_type === "complete") {
      roundState.status = "COMPLETED";
      roundState.needs_next_prompt = false;
      return { round_state: roundState, finished: true };
    }
    return this.handleAction(roundState, action);
  }

  protected handleAction(_roundState: RoundState, action: RoundActionInput): RoundTransitionResult {
    throw new Error(`Unsupported action '${action.action_type}' for ${this.slug}.`);
  }

  completeRound(engineState: EngineState): EngineState {
    return { ...engineState, rounds_played: (engineState.rounds_played || 0) + 1 };
  }

  canSwitch(_engineState: EngineState, roundState: RoundState | null): boolean {
    if (!roundState) return true;
    return roundState.status === "COMPLETED" || roundState.status === "SKIPPED";
  }
}
