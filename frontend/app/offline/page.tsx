"use client";

import { WifiOff } from "lucide-react";
import { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { GameplayStage } from "@/components/games/GameplayStage";
import { pickOfflinePrompt } from "@/features/games/pilotPack";
import { getOfflineEngine, listOfflineGameDefinitions } from "@/features/games/registry";
import { GameSessionSnapshot } from "@/lib/types";

export default function OfflineClassicPage() {
  const [playersInput, setPlayersInput] = useState("Player 1, Player 2, Player 3");
  const [selectedGame, setSelectedGame] = useState("truth_or_dare");
  const [session, setSession] = useState<GameSessionSnapshot | null>(null);
  const [scores, setScores] = useState<Record<string, number>>({});

  const games = listOfflineGameDefinitions();
  const names = playersInput
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
  const minPlayers = games.find((g) => g.slug === selectedGame)?.min_players ?? 2;

  const startOffline = () => {
    if (names.length < minPlayers) return;

    const engine = getOfflineEngine(selectedGame);
    const playerObjs = names.map((name, idx) => ({
      id: `off_${idx + 1}`,
      source_profile_id: null,
      display_name: name,
      age_snapshot: null,
      age_band_snapshot: "unknown" as const,
      adult_confirmed: false,
      turn_count: 0,
      targeted_count: 0,
      score: 0,
      seat_order: idx,
      is_active: true,
    }));

    const ctx = {
      players: playerObjs.map((p) => p.id),
      maturityMode: "normal" as const,
      deviceMode: "pass_the_phone" as const,
      configuration: {},
    };
    const engState = engine.initialize(ctx);
    const promptItem = pickOfflinePrompt(selectedGame);
    const roundState = engine.createRound(engState, {
      activePlayerId: playerObjs[0].id,
      targetPlayerId: playerObjs[1].id,
      promptPayload: {
        prompt_text: promptItem.en,
        options: promptItem.options_en || [],
      },
    });

    setScores(Object.fromEntries(playerObjs.map((p) => [p.id, 0])));
    setSession({
      id: "offline-session",
      status: "ACTIVE",
      device_mode: "pass_the_phone",
      maturity_mode: "normal",
      locale: "en",
      rotation_mode: "single",
      round_limit: null,
      current_round_number: 1,
      current_game_slug: selectedGame,
      state_revision: 1,
      configuration: { selected_games: [selectedGame] },
      players: playerObjs,
      current_round: {
        id: "r1",
        round_number: 1,
        game_slug: selectedGame,
        status: roundState.status,
        active_player_id: roundState.active_player_id,
        target_player_id: roundState.target_player_id,
        rendered_payload: roundState.public_state.prompt as Record<string, unknown>,
        public_state: roundState.public_state,
        allowed_actions: engine.allowedActions(roundState),
        deadline_at: null,
      },
      results: null,
      started_at: new Date().toISOString(),
      completed_at: null,
    });
  };

  const applyOfflineAction = (
    actionType: string,
    payload: Record<string, unknown> = {},
    actorId?: string | null
  ) => {
    if (!session || !session.current_round) return;
    const engine = getOfflineEngine(session.current_round.game_slug);
    const curRound = session.current_round;
    const rs = {
      game_slug: curRound.game_slug,
      status: curRound.status,
      active_player_id: curRound.active_player_id,
      target_player_id: curRound.target_player_id,
      public_state: { ...curRound.public_state },
      private_state: (session.configuration._private as Record<string, unknown>) || {},
      score_deltas: {} as Record<string, number>,
    };

    const res = engine.applyAction(rs, { action_type: actionType, actor_id: actorId, payload });
    const nextScores = { ...scores };
    Object.entries(res.round_state.score_deltas).forEach(([pid, d]) => {
      nextScores[pid] = (nextScores[pid] || 0) + d;
    });
    setScores(nextScores);

    if (res.round_state.needs_prompt_kind || res.round_state.needs_next_prompt) {
      const pItem = pickOfflinePrompt(
        curRound.game_slug,
        res.round_state.needs_prompt_kind || undefined
      );
      res.round_state.public_state.prompt = {
        prompt_text: pItem.en,
        options: pItem.options_en || [],
      };
    }

    if (res.finished) {
      const nextNum = session.current_round_number + 1;
      const nextPlayer = session.players[(nextNum - 1) % session.players.length];
      const nextPrompt = pickOfflinePrompt(curRound.game_slug);
      const fresh = engine.createRound(
        {
          game_slug: curRound.game_slug,
          players: session.players.map((p) => p.id),
          configuration: {},
          rounds_played: nextNum - 1,
        },
        {
          activePlayerId: nextPlayer.id,
          targetPlayerId: null,
          promptPayload: {
            prompt_text: nextPrompt.en,
            options: nextPrompt.options_en || [],
          },
        }
      );
      setSession({
        ...session,
        current_round_number: nextNum,
        configuration: { selected_games: [curRound.game_slug] },
        players: session.players.map((p) => ({ ...p, score: nextScores[p.id] || 0 })),
        current_round: {
          id: `r${nextNum}`,
          round_number: nextNum,
          game_slug: curRound.game_slug,
          status: fresh.status,
          active_player_id: fresh.active_player_id,
          target_player_id: fresh.target_player_id,
          rendered_payload: fresh.public_state.prompt as Record<string, unknown>,
          public_state: fresh.public_state,
          allowed_actions: engine.allowedActions(fresh),
          deadline_at: null,
        },
      });
      return;
    }

    setSession({
      ...session,
      configuration: { ...session.configuration, _private: res.round_state.private_state },
      players: session.players.map((p) => ({ ...p, score: nextScores[p.id] || 0 })),
      current_round: {
        ...curRound,
        status: res.round_state.status,
        rendered_payload: (res.round_state.public_state.prompt as Record<string, unknown>) || curRound.rendered_payload,
        public_state: res.round_state.public_state,
        allowed_actions: engine.allowedActions(res.round_state),
      },
    });
  };

  if (session) {
    return (
      <GameplayStage
        session={session}
        isOffline
        onAction={applyOfflineAction}
        onSkip={() => applyOfflineAction("skip")}
        onFinish={() => setSession({ ...session, status: "COMPLETED" })}
        onReplay={() => setSession(null)}
      />
    );
  }

  return (
    <AppShell>
      <div className="max-w-xl mx-auto space-y-6">
        <div className="flex items-center gap-3">
          <WifiOff className="h-6 w-6 text-teal-400" />
          <div>
            <h1 className="font-[family-name:var(--font-display)] text-2xl font-bold">
              Offline Classic Mode
            </h1>
            <p className="text-xs text-[var(--text-secondary)]">
              Runs 100% locally in your browser using the deterministic TypeScript parity engines.
            </p>
          </div>
        </div>

        <div className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 space-y-4">
          <label className="block space-y-1 text-sm font-medium">
            <span>Players (comma separated)</span>
            <input
              value={playersInput}
              onChange={(e) => setPlayersInput(e.target.value)}
              className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm min-h-[44px]"
            />
          </label>
          <label className="block space-y-1 text-sm font-medium">
            <span>Game</span>
            <select
              value={selectedGame}
              onChange={(e) => setSelectedGame(e.target.value)}
              className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm min-h-[44px]"
            >
              {games.map((g) => (
                <option key={g.slug} value={g.slug}>
                  {g.name}
                </option>
              ))}
            </select>
          </label>
          {names.length < minPlayers && (
            <p role="alert" className="text-xs text-amber-300">
              Add at least {minPlayers} players for this game.
            </p>
          )}

          <button
            type="button"
            onClick={startOffline}
            disabled={names.length < minPlayers}
            className="w-full min-h-[48px] rounded-2xl bg-teal-600 hover:bg-teal-500 text-white font-semibold text-sm disabled:opacity-40"
          >
            Start Offline Game
          </button>
        </div>
      </div>
    </AppShell>
  );
}
