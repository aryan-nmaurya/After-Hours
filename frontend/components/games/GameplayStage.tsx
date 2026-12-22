"use client";

import {
  Check,
  Eye,
  Flag,
  Pause,
  Play,
  QrCode,
  RotateCcw,
  SkipForward,
  SlidersHorizontal,
  Sparkles,
  Square,
  ThumbsUp,
  Timer,
  Trophy,
} from "lucide-react";
import { motion } from "motion/react";
import { useEffect, useMemo, useRef, useState } from "react";
import { GameEmblem, getGameArt } from "@/components/games/GameArtwork";
import { MOOD_CATALOGUE } from "@/features/games/pilotPack";
import { GameSessionSnapshot, MoodMode, SessionPlayer } from "@/lib/types";

interface GameplayStageProps {
  session: GameSessionSnapshot;
  onAction: (actionType: string, payload?: Record<string, unknown>, actorId?: string | null) => void;
  onSkip: () => void;
  onDecline?: () => void;
  onPause?: () => void;
  onResume?: () => void;
  onFinish: () => void;
  onReplay?: () => void;
  onReport?: (reason: string) => void;
  onOpenRoom?: () => void;
  onUpdateMoods?: (moodMode: MoodMode, selectedMoods: string[]) => void;
  onPlaytestRate?: (liked: boolean) => void;
  isBusy?: boolean;
  isOffline?: boolean;
}

export function GameplayStage({
  session,
  onAction,
  onSkip,
  onDecline,
  onPause,
  onResume,
  onFinish,
  onReplay,
  onReport,
  onOpenRoom,
  onUpdateMoods,
  onPlaytestRate,
  isBusy = false,
  isOffline = false,
}: GameplayStageProps) {
  const round = session.current_round;
  const players = useMemo(() => session.players || [], [session.players]);
  const playerMap: Record<string, SessionPlayer> = Object.fromEntries(
    players.map((p) => [p.id, p])
  );

  const [handoffUnlocked, setHandoffUnlocked] = useState(false);
  const [statements, setStatements] = useState(["", "", ""]);
  const [lieIndex, setLieIndex] = useState<number>(0);
  const [secretAnswer, setSecretAnswer] = useState("");
  const [guessText, setGuessText] = useState("");
  const [selectedGuesserId, setSelectedGuesserId] = useState("");
  const [shortText, setShortText] = useState("");
  const [reportOpen, setReportOpen] = useState(false);
  const [reportReason, setReportReason] = useState("Awkward phrasing");
  const [ratedRoundId, setRatedRoundId] = useState<string | null>(null);
  const [moodDrawerOpen, setMoodDrawerOpen] = useState(false);
  const [draftMoodMode, setDraftMoodMode] = useState<MoodMode>(session.mood_mode || "mix");
  const [draftMoods, setDraftMoods] = useState<string[]>(
    session.selected_moods?.length ? session.selected_moods : ["funny"]
  );
  const [secondsLeft, setSecondsLeft] = useState<number | null>(null);

  const roundKey = `${round?.id}:${round?.round_number}`;
  const activePlayerId = round?.active_player_id;
  const isSurpriseRound = Boolean(round?.rendered_payload?.is_surprise_round);
  const resetRoundKey = useRef<string | null>(null);

  // Reset local turn form state whenever round changes. Snapshot updates within a round
  // (scores, votes) re-run this effect, so the ref keeps half-typed input from being cleared.
  useEffect(() => {
    if (resetRoundKey.current === roundKey) return;
    resetRoundKey.current = roundKey;
    setHandoffUnlocked(false);
    setStatements(["", "", ""]);
    setLieIndex(0);
    setSecretAnswer("");
    setGuessText("");
    setShortText("");
    const nonActive = players.find((p) => p.id !== activePlayerId);
    setSelectedGuesserId(nonActive?.id || players[0]?.id || "");
    if (isSurpriseRound && typeof navigator !== "undefined") {
      try {
        navigator.vibrate?.(40);
      } catch {
        // Ignore if unsupported
      }
    }
  }, [roundKey, activePlayerId, isSurpriseRound, players]);

  // Countdown timer for Rapid Fire / 5 Second Rule
  const timerStarted = Boolean(round?.public_state?.timer_started);
  const timerTotal = Number(round?.public_state?.timer_seconds || 0);
  useEffect(() => {
    if (!timerStarted || !timerTotal || round?.status !== "COLLECTING") {
      setSecondsLeft(null);
      return;
    }
    setSecondsLeft(timerTotal);
    const interval = setInterval(() => {
      setSecondsLeft((prev) => {
        if (prev === null || prev <= 1) {
          clearInterval(interval);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(interval);
  }, [round?.id, round?.status, timerStarted, timerTotal]);

  // Completed / Results Screen
  if (session.status === "COMPLETED") {
    const ranked = [...players].sort((a, b) => b.score - a.score || a.seat_order - b.seat_order);
    return (
      <div className="max-w-2xl mx-auto py-8 px-4 space-y-6">
        <div className="rounded-3xl border border-violet-500/40 bg-[var(--bg-surface)] p-6 sm:p-8 text-center space-y-4">
          <div className="mx-auto h-14 w-14 rounded-2xl bg-amber-500/20 border border-amber-400/40 flex items-center justify-center">
            <Trophy className="h-7 w-7 text-amber-300" />
          </div>
          <h1 className="font-[family-name:var(--font-display)] text-3xl font-bold">
            Session Complete
          </h1>
          <p className="text-sm text-[var(--text-secondary)]">
            {session.current_round_number} rounds played · {session.maturity_mode.toUpperCase()}{" "}
            mode
          </p>
        </div>

        <div className="rounded-3xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 space-y-3">
          <h2 className="font-[family-name:var(--font-display)] font-bold text-lg">Leaderboard</h2>
          <div className="space-y-2">
            {ranked.map((p, idx) => (
              <div
                key={p.id}
                className="flex items-center justify-between rounded-2xl bg-[var(--bg-elevated)] px-4 py-3"
              >
                <div className="flex items-center gap-3">
                  <span className="text-xs font-bold w-6 text-violet-300">#{idx + 1}</span>
                  <span className="font-semibold">{p.display_name}</span>
                </div>
                <span className="font-[family-name:var(--font-display)] font-bold text-teal-300">
                  {p.score} pts
                </span>
              </div>
            ))}
          </div>
        </div>

        <div className="flex flex-wrap gap-3">
          {onReplay && (
            <button
              type="button"
              onClick={onReplay}
              className="flex-1 min-h-[48px] rounded-2xl bg-gradient-to-r from-violet-600 to-pink-600 text-white font-semibold flex items-center justify-center gap-2"
            >
              <RotateCcw className="h-4 w-4" />
              Play Again
            </button>
          )}
          <a
            href="/home"
            className="flex-1 min-h-[48px] rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] font-semibold flex items-center justify-center"
          >
            Back Home
          </a>
        </div>
      </div>
    );
  }

  // Paused Screen
  if (session.status === "PAUSED") {
    return (
      <div className="max-w-lg mx-auto py-16 px-4 text-center space-y-5">
        <div className="rounded-3xl border border-amber-500/40 bg-[var(--bg-surface)] p-8 space-y-4">
          <Pause className="h-10 w-10 text-amber-400 mx-auto" />
          <h1 className="font-[family-name:var(--font-display)] text-2xl font-bold">
            Session Paused
          </h1>
          <p className="text-sm text-[var(--text-secondary)]">
            Take a breather. Resume anytime right at Round {session.current_round_number}.
          </p>
          <div className="flex gap-3 pt-2">
            {onResume && (
              <button
                type="button"
                onClick={onResume}
                className="flex-1 min-h-[48px] rounded-2xl bg-teal-600 hover:bg-teal-500 text-white font-semibold flex items-center justify-center gap-2"
              >
                <Play className="h-4 w-4" />
                Resume
              </button>
            )}
            <button
              type="button"
              onClick={onFinish}
              className="flex-1 min-h-[48px] rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] font-semibold"
            >
              End Session
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (!round) return null;

  const activePlayer = round.active_player_id ? playerMap[round.active_player_id] : null;
  const art = getGameArt(round.game_slug);
  const promptText =
    (round.rendered_payload?.prompt_text as string) ||
    ((round.public_state?.prompt as Record<string, unknown>)?.prompt_text as string) ||
    "";
  const options =
    (round.rendered_payload?.options as string[]) ||
    ((round.public_state?.prompt as Record<string, unknown>)?.options as string[]) ||
    [];
  const relationshipBadge = round.rendered_payload?.relationship_badge as string | undefined;
  const currentMoodLabel = round.rendered_payload?.mood_label as string | undefined;
  const optionalContactNotice = round.rendered_payload?.optional_contact_notice as
    | string
    | undefined;
  const coordinationMode = round.rendered_payload?.coordination_mode as string | undefined;
  const cvcMeta = round.rendered_payload?.cvc_meta as
    | {
        couple_a_label?: string;
        couple_b_label?: string;
        matchup_label?: string;
        instructions?: string;
        scoring_rule?: string;
        tie_breaker?: string;
      }
    | null
    | undefined;
  const handoffNeeded =
    Boolean(round.public_state?.handoff_required) && !handoffUnlocked && round.status === "SELECTING";

  const otherPlayers = players.filter((p) => p.id !== round.active_player_id);

  return (
    <div className="min-h-dvh flex flex-col justify-between max-w-5xl mx-auto px-4 py-4 sm:py-6 gap-4">
      {/* Top Bar */}
      <header className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-3 min-w-0">
          <GameEmblem slug={round.game_slug} size="sm" />
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <span className="text-xs font-semibold uppercase tracking-wider text-violet-300">
                Round {round.round_number}
                {session.round_limit ? ` / ${session.round_limit}` : ""}
              </span>
              <span className="text-[11px] px-2 py-0.5 rounded-full bg-[var(--bg-elevated)] text-[var(--text-secondary)]">
                {session.maturity_mode.toUpperCase()}
              </span>
              {isOffline && (
                <span className="text-[11px] px-2 py-0.5 rounded-full bg-teal-500/20 text-teal-300">
                  Offline Classic
                </span>
              )}
            </div>
            <p className="font-[family-name:var(--font-display)] font-bold text-sm sm:text-base truncate capitalize">
              {round.game_slug.replaceAll("_", " ")}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {onUpdateMoods && (
            <button
              type="button"
              onClick={() => {
                setDraftMoodMode(session.mood_mode || "mix");
                setDraftMoods(
                  session.selected_moods?.length ? session.selected_moods : ["funny"]
                );
                setMoodDrawerOpen((v) => !v);
              }}
              aria-label="Adjust session moods"
              className="min-h-[44px] px-3 flex items-center justify-center gap-1.5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-xs font-medium"
            >
              <SlidersHorizontal className="h-4 w-4 text-pink-400" />
              <span className="hidden sm:inline">Vibe</span>
            </button>
          )}
          {onOpenRoom && (
            <button
              type="button"
              onClick={onOpenRoom}
              aria-label="Room QR and join code"
              className="min-h-[44px] min-w-[44px] flex items-center justify-center rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)]"
            >
              <QrCode className="h-4 w-4" />
            </button>
          )}
          {onPause && (
            <button
              type="button"
              onClick={onPause}
              aria-label="Pause session"
              className="min-h-[44px] min-w-[44px] flex items-center justify-center rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)]"
            >
              <Pause className="h-4 w-4" />
            </button>
          )}
          <button
            type="button"
            onClick={onFinish}
            aria-label="End session"
            className="min-h-[44px] px-3 rounded-xl border border-rose-500/30 bg-rose-500/10 text-rose-300 text-xs font-semibold flex items-center gap-1.5"
          >
            <Square className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">End</span>
          </button>
        </div>
      </header>

      {moodDrawerOpen && onUpdateMoods && (
        <div className="rounded-2xl border border-pink-500/40 bg-[var(--bg-surface)] p-4 space-y-3 shadow-xl">
          <div className="flex items-center justify-between gap-2">
            <div>
              <p className="text-sm font-semibold">Adjust Active Vibes</p>
              <p className="text-xs text-[var(--text-secondary)]">
                Switch modes or remove moods anytime without resetting played questions.
              </p>
            </div>
            <div className="flex gap-1.5">
              {(["single", "mix", "surprise"] as MoodMode[]).map((modeOpt) => (
                <button
                  key={modeOpt}
                  type="button"
                  onClick={() => setDraftMoodMode(modeOpt)}
                  className={`min-h-[36px] px-2.5 rounded-lg text-xs capitalize border ${
                    draftMoodMode === modeOpt
                      ? "bg-pink-500/20 border-pink-400 text-pink-100"
                      : "bg-[var(--bg-elevated)] border-[var(--border-subtle)] text-[var(--text-secondary)]"
                  }`}
                >
                  {modeOpt}
                </button>
              ))}
            </div>
          </div>

          {draftMoodMode !== "surprise" && (
            <div className="flex flex-wrap gap-1.5">
              {MOOD_CATALOGUE.filter((m) => !m.adultOnly || session.maturity_mode === "adult").map(
                (m) => {
                  const active = draftMoods.includes(m.id);
                  return (
                    <button
                      key={m.id}
                      type="button"
                      onClick={() => {
                        if (draftMoodMode === "single") {
                          setDraftMoods([m.id]);
                        } else {
                          setDraftMoods((prev) =>
                            prev.includes(m.id)
                              ? prev.length > 1
                                ? prev.filter((x) => x !== m.id)
                                : prev
                              : [...prev, m.id]
                          );
                        }
                      }}
                      className={`min-h-[36px] px-3 rounded-full text-xs border ${
                        active
                          ? "bg-pink-500/20 border-pink-400 text-pink-100"
                          : "bg-[var(--bg-elevated)] border-[var(--border-subtle)] text-[var(--text-secondary)]"
                      }`}
                    >
                      {m.label}
                    </button>
                  );
                }
              )}
            </div>
          )}

          <div className="flex justify-end gap-2">
            <button
              type="button"
              onClick={() => setMoodDrawerOpen(false)}
              className="min-h-[38px] px-3 rounded-xl border border-[var(--border-subtle)] text-xs"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={() => {
                onUpdateMoods(draftMoodMode, draftMoodMode === "surprise" ? [] : draftMoods);
                setMoodDrawerOpen(false);
              }}
              className="min-h-[38px] px-4 rounded-xl bg-pink-600 hover:bg-pink-500 text-white text-xs font-semibold"
            >
              Apply Vibes
            </button>
          </div>
        </div>
      )}

      {/* Main Card + Optional Desktop Player Rail */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-4 gap-5 items-center">
        <motion.div
          key={`${round.id}-${round.status}`}
          initial={{ opacity: 0.9, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          className="lg:col-span-3 rounded-3xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-6 sm:p-8 space-y-6 shadow-2xl"
          aria-live="polite"
        >
          {/* Active Player Spotlight */}
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex flex-wrap items-center gap-2">
              {activePlayer ? (
                <span className="inline-flex items-center gap-2 rounded-full bg-violet-500/20 border border-violet-400/40 px-3.5 py-1.5 text-sm font-semibold text-violet-200">
                  <Sparkles className="h-4 w-4" />
                  {activePlayer.display_name}&apos;s Turn
                </span>
              ) : (
                <span className="inline-flex items-center gap-2 rounded-full bg-teal-500/20 border border-teal-400/40 px-3.5 py-1.5 text-sm font-semibold text-teal-200">
                  Group Round · Everyone Plays
                </span>
              )}
              {relationshipBadge && (
                <span className="text-xs px-2.5 py-1 rounded-full bg-pink-500/15 border border-pink-400/30 text-pink-200 capitalize">
                  {relationshipBadge.replaceAll("_", " ")}
                </span>
              )}
              {currentMoodLabel && (
                <span className="text-xs px-2.5 py-1 rounded-full bg-amber-500/15 border border-amber-400/30 text-amber-200">
                  {currentMoodLabel}
                </span>
              )}
              {isSurpriseRound && (
                <span className="text-xs px-2.5 py-1 rounded-full bg-gradient-to-r from-fuchsia-500/25 to-pink-500/25 border border-fuchsia-400/40 text-fuchsia-200 font-semibold animate-pulse">
                  Surprise Twist
                </span>
              )}
            </div>

            <div className="flex items-center gap-1">
              {onPlaytestRate && Boolean(round.rendered_payload?.template_id) && ratedRoundId !== round.id && (
                <button
                  type="button"
                  onClick={() => {
                    setRatedRoundId(round.id);
                    onPlaytestRate(true);
                  }}
                  aria-label="Mark prompt entertaining"
                  className="min-h-[44px] min-w-[44px] flex items-center justify-center rounded-xl text-[var(--text-secondary)] hover:text-teal-300"
                >
                  <ThumbsUp className="h-4 w-4" />
                </button>
              )}
              {onReport && (
                <button
                  type="button"
                  onClick={() => setReportOpen((v) => !v)}
                  aria-label="Report prompt"
                  className="min-h-[44px] min-w-[44px] flex items-center justify-center rounded-xl text-[var(--text-secondary)] hover:text-amber-300"
                >
                  <Flag className="h-4 w-4" />
                </button>
              )}
            </div>
          </div>

          {reportOpen && onReport && (
            <div className="rounded-2xl border border-amber-500/40 bg-amber-500/10 p-3 flex flex-wrap items-center gap-2">
              <select
                value={reportReason}
                onChange={(e) => setReportReason(e.target.value)}
                className="flex-1 rounded-xl bg-[var(--bg-surface)] px-3 py-2 text-xs min-h-[40px]"
              >
                <option>Awkward phrasing</option>
                <option>Inappropriate for group</option>
                <option>Unclear wording</option>
              </select>
              <button
                type="button"
                onClick={() => {
                  onReport(reportReason);
                  setReportOpen(false);
                }}
                className="min-h-[40px] px-3 rounded-xl bg-amber-500 text-slate-950 text-xs font-semibold"
              >
                Submit Report
              </button>
            </div>
          )}

          {/* Privacy Handoff Curtain */}
          {handoffNeeded ? (
            <div className="rounded-2xl border border-pink-500/40 bg-gradient-to-br from-pink-950/40 to-[var(--bg-elevated)] p-6 text-center space-y-4">
              <Eye className="h-8 w-8 text-pink-400 mx-auto" />
              <h2 className="font-[family-name:var(--font-display)] text-2xl font-bold">
                Pass the phone to {activePlayer?.display_name || "Active Player"}
              </h2>
              <p className="text-sm text-[var(--text-secondary)]">
                Make sure nobody else is peeking at the screen before continuing.
              </p>
              <button
                type="button"
                onClick={() => setHandoffUnlocked(true)}
                className="min-h-[48px] px-6 rounded-2xl bg-pink-600 hover:bg-pink-500 text-white font-semibold text-sm"
              >
                I&apos;m {activePlayer?.display_name} — Reveal
              </button>
            </div>
          ) : (
            <div className="space-y-5">
              {/* Game-Specific Interactive Stage */}
              {round.game_slug === "truth_or_dare" && round.status === "SELECTING" ? (
                <div className="space-y-4 text-center py-4">
                  <h2 className="font-[family-name:var(--font-display)] text-2xl sm:text-3xl font-bold">
                    Choose your path
                  </h2>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <button
                      type="button"
                      disabled={isBusy}
                      onClick={() => onAction("choose_kind", { kind: "truth" }, round.active_player_id)}
                      className="min-h-[96px] rounded-2xl border border-teal-400/50 bg-teal-500/15 hover:bg-teal-500/25 font-[family-name:var(--font-display)] text-2xl font-bold text-teal-200 transition-colors"
                    >
                      TRUTH
                    </button>
                    <button
                      type="button"
                      disabled={isBusy}
                      onClick={() => onAction("choose_kind", { kind: "dare" }, round.active_player_id)}
                      className="min-h-[96px] rounded-2xl border border-pink-400/50 bg-pink-500/15 hover:bg-pink-500/25 font-[family-name:var(--font-display)] text-2xl font-bold text-pink-200 transition-colors"
                    >
                      DARE
                    </button>
                  </div>
                </div>
              ) : (
                <>
                  {/* Main Prompt Text (with Structured Couple vs Couple UI Presentation) */}
                  {promptText && (
                    <div className="space-y-3">
                      <div className="flex flex-wrap items-center gap-2">
                        {round.public_state?.chosen_kind ? (
                          <span
                            className={`inline-block text-xs font-bold uppercase px-2.5 py-0.5 rounded-full border ${art.accent}`}
                          >
                            {String(round.public_state.chosen_kind)}
                          </span>
                        ) : null}
                        {coordinationMode === "table_coordinated" && (
                          <span className="inline-block text-[11px] font-semibold uppercase tracking-wide px-2.5 py-0.5 rounded-full border border-indigo-400/35 bg-indigo-500/15 text-indigo-200">
                            Table Coordinated
                          </span>
                        )}
                      </div>

                      {cvcMeta?.couple_a_label && cvcMeta?.couple_b_label && (
                        <div className="rounded-2xl border border-pink-500/35 bg-gradient-to-r from-pink-500/12 via-[var(--bg-elevated)] to-violet-500/12 p-3 flex flex-wrap items-center justify-center gap-2 sm:gap-3">
                          <span className="px-3 py-1 rounded-full bg-pink-500/20 border border-pink-400/40 text-xs sm:text-sm font-bold text-pink-100">
                            {cvcMeta.couple_a_label}
                          </span>
                          <span className="text-[11px] font-black uppercase tracking-widest text-amber-300">
                            VS
                          </span>
                          <span className="px-3 py-1 rounded-full bg-violet-500/20 border border-violet-400/40 text-xs sm:text-sm font-bold text-violet-100">
                            {cvcMeta.couple_b_label}
                          </span>
                        </div>
                      )}

                      <h2 className="font-[family-name:var(--font-display)] text-2xl sm:text-3xl font-bold leading-snug">
                        {cvcMeta?.instructions || promptText}
                      </h2>

                      {(cvcMeta?.scoring_rule || cvcMeta?.tie_breaker) && (
                        <div className="flex flex-wrap items-center gap-2 text-xs">
                          {cvcMeta.scoring_rule && (
                            <span className="inline-flex items-center gap-1.5 rounded-xl border border-teal-400/35 bg-teal-500/10 px-3 py-1.5 font-semibold text-teal-200">
                              Scoring: {cvcMeta.scoring_rule}
                            </span>
                          )}
                          {cvcMeta.tie_breaker && (
                            <span className="inline-flex items-center gap-1.5 rounded-xl border border-amber-400/35 bg-amber-500/10 px-3 py-1.5 font-semibold text-amber-200">
                              Tie-Breaker: {cvcMeta.tie_breaker}
                            </span>
                          )}
                        </div>
                      )}

                      {optionalContactNotice && (
                        <p className="text-xs text-teal-300/90 bg-teal-500/10 border border-teal-500/25 rounded-xl px-3 py-2">
                          {optionalContactNotice}
                        </p>
                      )}
                    </div>
                  )}

                  {/* Would You Rather / This or That Options */}
                  {(round.game_slug === "would_you_rather" || round.game_slug === "this_or_that") &&
                    options.length >= 2 && (
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                        {options.slice(0, 2).map((opt, idx) => {
                          const code = idx === 0 ? "A" : "B";
                          return (
                            <button
                              key={code}
                              type="button"
                              disabled={isBusy || round.status === "REVEAL"}
                              onClick={() =>
                                onAction(
                                  round.game_slug === "this_or_that" ? "pick_option" : "cast_choice",
                                  { option: code },
                                  selectedGuesserId || players[0]?.id
                                )
                              }
                              className="min-h-[72px] rounded-2xl border border-violet-400/40 bg-[var(--bg-elevated)] hover:border-violet-400 p-4 text-left font-semibold text-sm sm:text-base transition-colors"
                            >
                              <span className="text-xs text-violet-300 block mb-1">Option {code}</span>
                              {opt}
                            </button>
                          );
                        })}
                      </div>
                    )}

                  {round.game_slug === "would_you_rather" && round.status === "REVEAL" && (
                    <div className="rounded-2xl bg-[var(--bg-elevated)] p-4 flex justify-between text-sm font-semibold">
                      <span>Option A: {String(round.public_state.pct_a || 0)}%</span>
                      <span>Option B: {String(round.public_state.pct_b || 0)}%</span>
                    </div>
                  )}

                  {/* Never Have I Ever */}
                  {round.game_slug === "never_have_i_ever" && round.status !== "REVEAL" && (
                    <div className="space-y-3">
                      <div className="flex flex-wrap gap-2">
                        {["have", "never", "pass"].map((choice) => (
                          <button
                            key={choice}
                            type="button"
                            onClick={() =>
                              onAction("submit_response", { choice }, selectedGuesserId)
                            }
                            className="min-h-[44px] px-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] capitalize text-sm font-medium"
                          >
                            {choice}
                          </button>
                        ))}
                        <button
                          type="button"
                          onClick={() => onAction("reveal")}
                          className="min-h-[44px] px-4 rounded-xl bg-teal-600 text-white text-sm font-semibold"
                        >
                          Reveal Totals ({Number(round.public_state.response_count || 0)})
                        </button>
                      </div>
                    </div>
                  )}
                  {round.game_slug === "never_have_i_ever" && round.status === "REVEAL" && (
                    <div className="grid grid-cols-3 gap-2 text-center">
                      <div className="rounded-xl bg-pink-500/15 p-3">
                        <p className="text-xs text-pink-300">Have</p>
                        <p className="text-xl font-bold">{String(round.public_state.have_count || 0)}</p>
                      </div>
                      <div className="rounded-xl bg-teal-500/15 p-3">
                        <p className="text-xs text-teal-300">Never</p>
                        <p className="text-xl font-bold">{String(round.public_state.never_count || 0)}</p>
                      </div>
                      <div className="rounded-xl bg-[var(--bg-elevated)] p-3">
                        <p className="text-xs text-[var(--text-secondary)]">Pass</p>
                        <p className="text-xl font-bold">{String(round.public_state.pass_count || 0)}</p>
                      </div>
                    </div>
                  )}

                  {/* Most Likely To */}
                  {round.game_slug === "most_likely_to" && round.status !== "REVEAL" && (
                    <div className="space-y-3">
                      <div className="flex items-center gap-2 text-xs text-[var(--text-secondary)]">
                        <span>Voter:</span>
                        <select
                          value={selectedGuesserId}
                          onChange={(e) => setSelectedGuesserId(e.target.value)}
                          className="rounded-lg bg-[var(--bg-elevated)] px-2 py-1 text-xs min-h-[36px]"
                        >
                          {players.map((p) => (
                            <option key={p.id} value={p.id}>
                              {p.display_name}
                            </option>
                          ))}
                        </select>
                      </div>
                      <div className="flex flex-wrap gap-2">
                        {players.map((p) => (
                          <button
                            key={p.id}
                            type="button"
                            onClick={() =>
                              onAction("submit_vote", { target_player_id: p.id }, selectedGuesserId)
                            }
                            className="min-h-[44px] px-4 rounded-xl border border-amber-500/30 bg-[var(--bg-elevated)] hover:bg-amber-500/20 text-sm font-medium"
                          >
                            Nominate {p.display_name}
                          </button>
                        ))}
                      </div>
                      <button
                        type="button"
                        onClick={() => onAction("reveal")}
                        className="min-h-[44px] px-5 rounded-xl bg-amber-500 text-slate-950 font-semibold text-sm"
                      >
                        Reveal Votes ({Number(round.public_state.vote_count || 0)})
                      </button>
                    </div>
                  )}
                  {round.game_slug === "most_likely_to" && round.status === "REVEAL" && (
                    <div className="rounded-2xl bg-amber-500/15 border border-amber-400/40 p-4">
                      <p className="text-xs uppercase font-bold text-amber-300">Most Likely Winner</p>
                      <p className="text-lg font-bold mt-1">
                        {((round.public_state.winner_ids as string[]) || [])
                          .map((id) => playerMap[id]?.display_name || "Player")
                          .join(", ") || "Tie / Verbal"}
                      </p>
                    </div>
                  )}

                  {/* Rapid Fire */}
                  {round.game_slug === "rapid_fire" && (
                    <div className="space-y-4">
                      <div className="flex items-center gap-4 text-sm font-semibold">
                        <span className="inline-flex items-center gap-1.5 text-rose-300">
                          <Timer className="h-4 w-4" />
                          {secondsLeft !== null
                            ? `${secondsLeft}s remaining`
                            : `${String(round.public_state.timer_seconds || 30)}s Burst`}
                        </span>
                        <span className="text-teal-300">
                          Answered: {String(round.public_state.items_answered || 0)}
                        </span>
                      </div>
                      {round.status === "PRESENTED" && (
                        <button
                          type="button"
                          onClick={() => onAction("start_timer")}
                          className="min-h-[48px] px-6 rounded-2xl bg-rose-600 text-white font-semibold text-sm"
                        >
                          Start Timer
                        </button>
                      )}
                      {round.status === "COLLECTING" && (
                        <div className="flex flex-wrap gap-3">
                          <button
                            type="button"
                            onClick={() => onAction("answer_item")}
                            className="min-h-[48px] px-5 rounded-xl bg-teal-600 text-white font-semibold text-sm"
                          >
                            Answered (+1)
                          </button>
                          <button
                            type="button"
                            onClick={() => onAction("pass_item")}
                            className="min-h-[48px] px-5 rounded-xl bg-[var(--bg-elevated)] border border-[var(--border-subtle)] text-sm font-medium"
                          >
                            Pass Card
                          </button>
                          <button
                            type="button"
                            onClick={() => onAction("finish_burst")}
                            className="min-h-[48px] px-5 rounded-xl bg-violet-600 text-white font-semibold text-sm"
                          >
                            Finish Burst
                          </button>
                        </div>
                      )}
                    </div>
                  )}

                  {/* 5 Second Rule */}
                  {round.game_slug === "five_second_rule" && (
                    <div className="space-y-4">
                      <div className="flex items-center gap-3 text-sm font-semibold text-amber-300">
                        <Timer className="h-4 w-4" />
                        <span>
                          {secondsLeft !== null
                            ? `${secondsLeft}s left!`
                            : `${String(round.public_state.timer_seconds || 5)}s Timer`}
                        </span>
                      </div>
                      {round.status === "PRESENTED" && (
                        <button
                          type="button"
                          onClick={() => onAction("start_timer")}
                          className="min-h-[48px] px-6 rounded-2xl bg-amber-500 text-slate-950 font-semibold text-sm"
                        >
                          Start 5s Timer
                        </button>
                      )}
                      {(round.status === "PRESENTED" || round.status === "COLLECTING") && (
                        <div className="flex gap-3">
                          <button
                            type="button"
                            onClick={() => onAction("judge", { outcome: "success" })}
                            className="min-h-[48px] px-5 rounded-xl bg-teal-600 text-white font-semibold text-sm"
                          >
                            Nailed 3! (+1)
                          </button>
                          <button
                            type="button"
                            onClick={() => onAction("judge", { outcome: "failed" })}
                            className="min-h-[48px] px-5 rounded-xl bg-[var(--bg-elevated)] text-sm font-medium"
                          >
                            Time&apos;s Up
                          </button>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Hot Seat */}
                  {round.game_slug === "hot_seat" && (
                    <div className="space-y-3">
                      <p className="text-xs font-semibold uppercase tracking-wider text-pink-300">
                        Hot Seat Question {Number(round.public_state.seat_index || 0) + 1} of{" "}
                        {Number(round.public_state.seat_prompts_total || 3)}
                      </p>
                      <div className="flex flex-wrap gap-3">
                        <button
                          type="button"
                          onClick={() => onAction("answer_prompt")}
                          className="min-h-[48px] px-5 rounded-xl bg-pink-600 text-white font-semibold text-sm"
                        >
                          Answered (+1)
                        </button>
                        <button
                          type="button"
                          onClick={() => onAction("skip_prompt")}
                          className="min-h-[48px] px-5 rounded-xl bg-[var(--bg-elevated)] border border-[var(--border-subtle)] text-sm font-medium"
                        >
                          Skip This Question
                        </button>
                        <button
                          type="button"
                          onClick={() => onAction("finish_seat")}
                          className="min-h-[48px] px-4 rounded-xl border border-[var(--border-subtle)] text-xs font-medium"
                        >
                          End Seat Early
                        </button>
                      </div>
                    </div>
                  )}

                  {/* Wrong Answers Only */}
                  {round.game_slug === "wrong_answers_only" && round.status !== "REVEAL" && (
                    <div className="space-y-3">
                      <div className="flex gap-2">
                        <select
                          value={selectedGuesserId}
                          onChange={(e) => setSelectedGuesserId(e.target.value)}
                          className="rounded-xl bg-[var(--bg-elevated)] px-3 py-2 text-xs min-h-[44px]"
                        >
                          {players.map((p) => (
                            <option key={p.id} value={p.id}>
                              {p.display_name}
                            </option>
                          ))}
                        </select>
                        <input
                          value={shortText}
                          onChange={(e) => setShortText(e.target.value)}
                          placeholder="Type a terrible wrong answer..."
                          className="flex-1 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm min-h-[44px]"
                        />
                        <button
                          type="button"
                          onClick={() => {
                            if (shortText.trim()) {
                              onAction("submit_answer", { text: shortText }, selectedGuesserId);
                              setShortText("");
                            }
                          }}
                          className="min-h-[44px] px-4 rounded-xl bg-teal-600 text-white text-sm font-semibold"
                        >
                          Submit
                        </button>
                      </div>
                      <button
                        type="button"
                        onClick={() => onAction("reveal")}
                        className="min-h-[44px] px-4 rounded-xl bg-violet-600 text-white text-sm font-semibold"
                      >
                        Reveal Answers ({Number(round.public_state.submission_count || 0)})
                      </button>
                    </div>
                  )}
                  {round.game_slug === "wrong_answers_only" && round.status === "REVEAL" && (
                    <div className="space-y-2">
                      {Object.entries(
                        (round.public_state.submissions as Record<string, string>) || {}
                      ).map(([pid, ans]) => (
                        <button
                          key={pid}
                          type="button"
                          onClick={() => onAction("pick_winner", { winner_id: pid })}
                          className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] hover:border-teal-400 p-3 text-left flex justify-between items-center text-sm"
                        >
                          <span>&ldquo;{ans}&rdquo;</span>
                          <span className="text-xs text-teal-300 font-semibold">
                            Pick {playerMap[pid]?.display_name || "Player"} (+1)
                          </span>
                        </button>
                      ))}
                    </div>
                  )}

                  {/* Finish the Sentence */}
                  {round.game_slug === "finish_the_sentence" && (
                    <div className="flex gap-2">
                      <input
                        value={shortText}
                        onChange={(e) => setShortText(e.target.value)}
                        placeholder="Optional: type your ending or say it aloud..."
                        className="flex-1 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm min-h-[44px]"
                      />
                    </div>
                  )}

                  {/* Two Truths and a Lie */}
                  {round.game_slug === "two_truths_and_a_lie" && round.status === "SELECTING" && (
                    <div className="space-y-3">
                      {statements.map((val, idx) => (
                        <div key={idx} className="flex items-center gap-2">
                          <input
                            type="radio"
                            name="lie_idx"
                            checked={lieIndex === idx}
                            onChange={() => setLieIndex(idx)}
                            aria-label={`Mark statement ${idx + 1} as the lie`}
                            className="h-4 w-4 accent-pink-500"
                          />
                          <input
                            value={val}
                            onChange={(e) => {
                              const next = [...statements];
                              next[idx] = e.target.value;
                              setStatements(next);
                            }}
                            placeholder={`Statement ${idx + 1} ${lieIndex === idx ? "(THE LIE)" : "(Truth)"}`}
                            className="flex-1 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm min-h-[44px]"
                          />
                        </div>
                      ))}
                      <button
                        type="button"
                        disabled={statements.some((s) => !s.trim())}
                        onClick={() =>
                          onAction(
                            "submit_statements",
                            { statements, lie_index: lieIndex },
                            round.active_player_id
                          )
                        }
                        className="min-h-[44px] px-5 rounded-xl bg-fuchsia-600 text-white text-sm font-semibold disabled:opacity-40"
                      >
                        Lock Statements &amp; Hide Lie
                      </button>
                    </div>
                  )}
                  {round.game_slug === "two_truths_and_a_lie" && round.status === "COLLECTING" && (
                    <div className="space-y-3">
                      <div className="flex items-center gap-2 text-xs">
                        <span>Guesser:</span>
                        <select
                          value={selectedGuesserId}
                          onChange={(e) => setSelectedGuesserId(e.target.value)}
                          className="rounded-lg bg-[var(--bg-elevated)] px-2 py-1 min-h-[36px]"
                        >
                          {otherPlayers.map((p) => (
                            <option key={p.id} value={p.id}>
                              {p.display_name}
                            </option>
                          ))}
                        </select>
                      </div>
                      <div className="space-y-2">
                        {((round.public_state.statements as string[]) || []).map((st, idx) => (
                          <button
                            key={idx}
                            type="button"
                            onClick={() =>
                              onAction("submit_guess", { guess_index: idx }, selectedGuesserId)
                            }
                            className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] hover:border-fuchsia-400 p-3 text-left text-sm"
                          >
                            {idx + 1}. {st}
                          </button>
                        ))}
                      </div>
                      <button
                        type="button"
                        onClick={() => onAction("reveal")}
                        className="min-h-[44px] px-5 rounded-xl bg-fuchsia-600 text-white text-sm font-semibold"
                      >
                        Reveal The Lie ({Number(round.public_state.guess_count || 0)} guesses)
                      </button>
                    </div>
                  )}
                  {round.game_slug === "two_truths_and_a_lie" && round.status === "REVEAL" && (
                    <div className="rounded-2xl bg-fuchsia-500/15 border border-fuchsia-400/40 p-4">
                      <p className="text-xs uppercase font-bold text-fuchsia-300">The Lie Was</p>
                      <p className="text-lg font-bold mt-1">
                        {
                          ((round.public_state.statements as string[]) || [])[
                            Number(round.public_state.lie_index || 0)
                          ]
                        }
                      </p>
                    </div>
                  )}

                  {/* Friendship Test */}
                  {round.game_slug === "friendship_test" && round.status === "SELECTING" && (
                    <div className="space-y-3">
                      {options.length > 0 && (
                        <div className="flex flex-wrap gap-2">
                          {options.map((opt) => (
                            <button
                              key={opt}
                              type="button"
                              onClick={() => setSecretAnswer(opt)}
                              className={`min-h-[44px] px-4 rounded-xl border text-sm ${
                                secretAnswer === opt
                                  ? "border-teal-400 bg-teal-500/20"
                                  : "border-[var(--border-subtle)] bg-[var(--bg-elevated)]"
                              }`}
                            >
                              {opt}
                            </button>
                          ))}
                        </div>
                      )}
                      <input
                        value={secretAnswer}
                        onChange={(e) => setSecretAnswer(e.target.value)}
                        placeholder="Lock your secret answer..."
                        className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm min-h-[44px]"
                      />
                      <button
                        type="button"
                        disabled={!secretAnswer.trim()}
                        onClick={() =>
                          onAction(
                            "submit_secret_answer",
                            { answer: secretAnswer },
                            round.active_player_id
                          )
                        }
                        className="min-h-[44px] px-5 rounded-xl bg-teal-600 text-white text-sm font-semibold disabled:opacity-40"
                      >
                        Lock Secret Answer
                      </button>
                    </div>
                  )}
                  {round.game_slug === "friendship_test" && round.status === "COLLECTING" && (
                    <div className="space-y-3">
                      <div className="flex items-center gap-2 text-xs">
                        <span>Guesser:</span>
                        <select
                          value={selectedGuesserId}
                          onChange={(e) => setSelectedGuesserId(e.target.value)}
                          className="rounded-lg bg-[var(--bg-elevated)] px-2 py-1 min-h-[36px]"
                        >
                          {otherPlayers.map((p) => (
                            <option key={p.id} value={p.id}>
                              {p.display_name}
                            </option>
                          ))}
                        </select>
                      </div>
                      {options.length > 0 ? (
                        <div className="flex flex-wrap gap-2">
                          {options.map((opt) => (
                            <button
                              key={opt}
                              type="button"
                              onClick={() =>
                                onAction("submit_guess", { guess: opt }, selectedGuesserId)
                              }
                              className="min-h-[44px] px-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-sm"
                            >
                              Guess: {opt}
                            </button>
                          ))}
                        </div>
                      ) : (
                        <div className="flex gap-2">
                          <input
                            value={guessText}
                            onChange={(e) => setGuessText(e.target.value)}
                            placeholder="Type guess..."
                            className="flex-1 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm min-h-[44px]"
                          />
                          <button
                            type="button"
                            onClick={() => {
                              if (guessText.trim()) {
                                onAction("submit_guess", { guess: guessText }, selectedGuesserId);
                                setGuessText("");
                              }
                            }}
                            className="min-h-[44px] px-4 rounded-xl bg-teal-600 text-white text-sm font-semibold"
                          >
                            Lock Guess
                          </button>
                        </div>
                      )}
                      <button
                        type="button"
                        onClick={() => onAction("reveal")}
                        className="min-h-[44px] px-5 rounded-xl bg-violet-600 text-white text-sm font-semibold"
                      >
                        Reveal Answer ({Number(round.public_state.guess_count || 0)} guesses)
                      </button>
                    </div>
                  )}
                  {round.game_slug === "friendship_test" && round.status === "REVEAL" && (
                    <div className="rounded-2xl bg-teal-500/15 border border-teal-400/40 p-4">
                      <p className="text-xs uppercase font-bold text-teal-300">True Answer</p>
                      <p className="text-lg font-bold mt-1">
                        {String(round.public_state.secret_answer || "")}
                      </p>
                    </div>
                  )}
                </>
              )}
            </div>
          )}
        </motion.div>

        {/* Desktop Player & Score Rail */}
        <aside className="hidden lg:block rounded-3xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-4 space-y-3">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[var(--text-secondary)]">
            Players
          </h3>
          <div className="space-y-2">
            {players.map((p) => (
              <div
                key={p.id}
                className={`rounded-xl px-3 py-2 flex items-center justify-between text-xs ${
                  p.id === round.active_player_id
                    ? "bg-violet-500/20 border border-violet-400/40 font-semibold"
                    : "bg-[var(--bg-elevated)]"
                }`}
              >
                <span className="truncate">{p.display_name}</span>
                <span className="text-teal-300 font-bold">{p.score}</span>
              </div>
            ))}
          </div>
        </aside>
      </div>

      {/* Thumb-Friendly Action Bar */}
      <footer className="flex flex-wrap items-center justify-between gap-3 pt-2 pb-[env(safe-area-inset-bottom)]">
        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled={isBusy}
            onClick={onSkip}
            className="min-h-[48px] px-4 sm:px-5 rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] hover:bg-[var(--bg-elevated)] text-sm font-medium flex items-center gap-2"
          >
            <SkipForward className="h-4 w-4" />
            Skip (No Penalty)
          </button>
          {onDecline && optionalContactNotice && (
            <button
              type="button"
              disabled={isBusy}
              onClick={onDecline}
              className="min-h-[48px] px-4 rounded-2xl border border-pink-500/35 bg-pink-500/10 hover:bg-pink-500/20 text-pink-200 text-sm font-medium"
            >
              Decline Challenge
            </button>
          )}
        </div>

        {round.allowed_actions.includes("complete") && (
          <button
            type="button"
            disabled={isBusy}
            onClick={() =>
              onAction(
                "complete",
                round.game_slug === "finish_the_sentence" && shortText ? { text: shortText } : {}
              )
            }
            className="min-h-[48px] px-6 rounded-2xl bg-gradient-to-r from-violet-600 to-teal-600 text-white font-semibold text-sm flex items-center gap-2 shadow-lg shadow-violet-600/20"
          >
            <Check className="h-4 w-4" />
            Next Round
          </button>
        )}
      </footer>
    </div>
  );
}
