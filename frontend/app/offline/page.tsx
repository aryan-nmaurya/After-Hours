"use client";

import { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { GameEmblem } from "@/components/games/GameArtwork";
import { GameplayStage } from "@/components/games/GameplayStage";
import { Button, Notice, PageTitle, cx, fieldClass } from "@/components/ui";
import { pickOfflinePrompt } from "@/features/games/pilotPack";
import { getOfflineEngine, listOfflineGameDefinitions } from "@/features/games/registry";
import { GameSessionSnapshot } from "@/lib/types";

export default function OfflineClassicPage() {
  const [playersInput, setPlayersInput] = useState("Player 1, Player 2, Player 3");
  const [selectedGame, setSelectedGame] = useState("truth_or_dare");
  const [session, setSession] = useState<GameSessionSnapshot | null>(null);
  const [scores, setScores] = useState<Record<string, number>>({});
  const [problem, setProblem] = useState<string | null>(null);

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

    let res: ReturnType<typeof engine.applyAction>;
    try {
      res = engine.applyAction(rs, { action_type: actionType, actor_id: actorId, payload });
      setProblem(null);
    } catch (err) {
      setProblem((err as Error).message);
      return;
    }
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
        errorMessage={problem}
        onAction={applyOfflineAction}
        onSkip={() => applyOfflineAction("skip")}
        onFinish={() => setSession({ ...session, status: "COMPLETED" })}
        onReplay={() => setSession(null)}
      />
    );
  }

  return (
    <AppShell>
      <div className="mx-auto max-w-2xl space-y-5">
        <PageTitle title="No signal, no problem" sub="Pass one phone around. Nothing leaves this device." />
        <label className="block font-bold">
          Players, separated by commas
          <input value={playersInput} onChange={(e) => setPlayersInput(e.target.value)} className={cx(fieldClass, "mt-2")} />
        </label>
        <fieldset>
          <legend className="mb-2 font-bold">Game</legend>
          <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
            {games.map((g) => (
              <button
                key={g.slug}
                type="button"
                aria-pressed={selectedGame === g.slug}
                onClick={() => setSelectedGame(g.slug)}
                className={cx("tap flex items-center gap-3 rounded-3xl p-3 text-left text-sm font-extrabold", selectedGame === g.slug ? "bg-raised ring-4 ring-brand" : "bg-surface")}
              >
                <GameEmblem slug={g.slug} size="sm" />
                {g.name}
              </button>
            ))}
          </div>
        </fieldset>
        {names.length < minPlayers && <Notice>Add at least {minPlayers} players for this game.</Notice>}
        <div className="action-bar">
          <Button size="lg" className="w-full" disabled={names.length < minPlayers} onClick={startOffline}>
            Start Offline Game
          </Button>
        </div>
      </div>
    </AppShell>
  );
}
