"use client";

import { motion } from "motion/react";
import { Eye, Flag, MoreHorizontal, Pause, Play, QrCode, RotateCcw, SkipForward, SlidersHorizontal, ThumbsUp, X } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { GameEmblem } from "@/components/games/GameArtwork";
import { MoodArt, MoodGrid } from "@/components/MoodArt";
import { GAME_VIEWS } from "@/components/games/stage/games";
import type { Act } from "@/components/games/stage/shared";
import { Avatar, Button, ButtonLink, Chip, IconButton, Sheet, cx } from "@/components/ui";
import { fieldStyle, gameTheme } from "@/features/games/theme";
import { MOOD_CATALOGUE } from "@/features/games/pilotPack";
import { Engine } from "@/lib/engine";
import { feedback } from "@/lib/feedback";
import { shortNames } from "@/lib/names";
import { NATIVE } from "@/lib/platform";
import type { GameSessionSnapshot, MoodMode, SessionPlayer } from "@/lib/types";

interface GameplayStageProps {
  session: GameSessionSnapshot;
  onAction: Act;
  onSkip: () => void;
  onDecline?: () => void;
  onPause?: () => void;
  onResume?: () => void;
  /** Omit on screens that may not end the session, such as a room member's phone. */
  onFinish?: () => void;
  onReplay?: () => void;
  onReport?: (reason: string) => void;
  onOpenRoom?: () => void;
  onUpdateMoods?: (moodMode: MoodMode, selectedMoods: string[]) => void;
  onPlaytestRate?: (liked: boolean) => void;
  isBusy?: boolean;
  isOffline?: boolean;
  selfPlayerId?: string | null;
  errorMessage?: string | null;
}

const REPORT_REASONS = ["Awkward phrasing", "Inappropriate for group", "Unclear wording"];

const label = (value: string) => value.replaceAll("_", " ").replace(/^\w/, (c) => c.toUpperCase());

export function GameplayStage(props: GameplayStageProps) {
  const { session } = props;
  if (session.status === "COMPLETED") return <Results {...props} />;
  if (session.status === "PAUSED") return <Paused {...props} />;
  if (!session.current_round) return null;
  return <Round {...props} />;
}

function Round({
  session,
  onAction,
  onSkip,
  onDecline,
  onPause,
  onFinish,
  onReport,
  onOpenRoom,
  onUpdateMoods,
  onPlaytestRate,
  isBusy = false,
  isOffline = false,
  selfPlayerId,
  errorMessage,
}: GameplayStageProps) {
  const round = session.current_round!;
  const players = useMemo(() => session.players || [], [session.players]);
  const theme = gameTheme(round.game_slug);
  const View = GAME_VIEWS[round.game_slug];
  const payload = round.rendered_payload || {};
  const prompt = (round.public_state?.prompt || {}) as Record<string, unknown>;
  const promptText = (payload.prompt_text || (prompt.prompt_text as string) || "") as string;
  const options = (payload.options || (prompt.options as string[]) || []) as string[];
  const cvc = payload.cvc_meta as
    | { couple_a_label?: string; couple_b_label?: string; instructions?: string; scoring_rule?: string; tie_breaker?: string }
    | null
    | undefined;
  const exhausted = Boolean(payload.pool_exhausted);
  const active = players.find((p) => p.id === round.active_player_id);
  const target = players.find((p) => p.id === round.target_player_id);
  const choosing = round.game_slug === "truth_or_dare" && round.status === "SELECTING";

  const [unlockedRound, setUnlockedRound] = useState<string | null>(null);
  const [sheet, setSheet] = useState<"menu" | "mood" | "end" | "report" | null>(null);
  const [ratedRound, setRatedRound] = useState<string | null>(null);
  const completion = useRef("");

  // Full screen while a card is up; the system bars return on every other screen.
  useEffect(() => {
    if (!NATIVE) return;
    void Engine.immersive({ on: true });
    return () => {
      void Engine.immersive({ on: false });
    };
  }, []);

  useEffect(() => {
    completion.current = "";
    if (payload.is_surprise_round) feedback("reveal");
  }, [round.id, payload.is_surprise_round]);

  const handoff = Boolean(round.public_state?.handoff_required) && round.status === "SELECTING" && !selfPlayerId && unlockedRound !== round.id;
  const canComplete = round.allowed_actions.includes("complete") && !exhausted && !handoff;

  return (
    <div className="field flex min-h-dvh flex-col" style={fieldStyle(round.game_slug)}>
      <div className="safe-t mx-auto flex w-full max-w-2xl flex-1 flex-col px-4">
        <header className="flex items-center gap-2">
          {onFinish ? (
            <IconButton variant="glass" label="End session" onClick={() => setSheet("end")}>
              <X className="h-5 w-5" />
            </IconButton>
          ) : null}
          <div className="min-w-0 flex-1 text-center">
            <h1 className="truncate text-lg font-extrabold leading-tight">{theme.name}</h1>
            <p className="text-xs font-bold opacity-85">
              Round {round.round_number}
              {session.round_limit ? ` of ${session.round_limit}` : ""}
              {isOffline ? " · Offline Classic" : ""}
            </p>
          </div>
          {onUpdateMoods && (
            <IconButton variant="glass" label="Adjust session moods" onClick={() => setSheet("mood")}>
              <SlidersHorizontal className="h-5 w-5" />
            </IconButton>
          )}
          {onPause && (
            <IconButton variant="glass" label="Pause session" onClick={onPause}>
              <Pause className="h-5 w-5" />
            </IconButton>
          )}
          {(onOpenRoom || onReport || onPlaytestRate) && (
            <IconButton variant="glass" label="More options" onClick={() => setSheet("menu")}>
              <MoreHorizontal className="h-5 w-5" />
            </IconButton>
          )}
        </header>

        <PlayerStrip players={players} activeId={round.active_player_id} />

        <motion.main
          key={`${round.id}-${round.status === "SELECTING" ? "pick" : "play"}`}
          initial={{ opacity: 0, y: 18, scale: 0.98 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          transition={{ duration: 0.18 }}
          className="flex flex-1 flex-col justify-center gap-4 py-2"
          aria-live="polite"
        >
          {handoff ? (
            <div className="space-y-5 text-center">
              <Eye className="mx-auto h-14 w-14" aria-hidden />
              <h2 className="text-4xl font-extrabold">Pass the phone to {active?.display_name || "the player"}</h2>
              <p className="font-semibold">Everyone else, eyes away.</p>
              <Button variant="paper" size="lg" className="w-full" onClick={() => setUnlockedRound(round.id)}>
                I&apos;m {active ? shortNames(players)[active.id] : "ready"}, show me
              </Button>
            </div>
          ) : (
            <>
              <div className="space-y-3 text-center">
                <p className="text-sm font-extrabold">
                  {active ? `${active.display_name}'s turn` : "Everyone plays"}
                  {target ? ` · with ${target.display_name}` : ""}
                </p>
                <div className="flex flex-wrap justify-center gap-1.5 text-xs font-bold">
                  {round.public_state?.chosen_kind ? <Tag strong>{label(String(round.public_state.chosen_kind))}</Tag> : null}
                  {payload.mood_label && (
                    <Tag>
                      <span className="inline-flex items-center gap-1.5">
                        <MoodArt mood={payload.selected_mood ?? "funny"} size={18} />
                        {payload.mood_label}
                      </span>
                    </Tag>
                  )}
                  {payload.relationship_badge && <Tag>{label(payload.relationship_badge)}</Tag>}
                  {payload.coordination_mode === "table_coordinated" && <Tag>Played at the table</Tag>}
                  {payload.is_surprise_round && <Tag strong>Surprise twist</Tag>}
                </div>

                {cvc?.couple_a_label && cvc?.couple_b_label && (
                  <div className="flex flex-wrap items-center justify-center gap-2">
                    <span className="glass rounded-full px-4 py-2 font-extrabold">{cvc.couple_a_label}</span>
                    <span className="text-2xl font-extrabold italic">vs</span>
                    <span className="glass rounded-full px-4 py-2 font-extrabold">{cvc.couple_b_label}</span>
                  </div>
                )}

                {exhausted ? (
                  <>
                    <h2 className="text-3xl font-extrabold">That deck is empty</h2>
                    <p className="font-semibold">{promptText}</p>
                    {onUpdateMoods && (
                      <Button variant="paper" onClick={() => setSheet("mood")}>
                        Change the vibe
                      </Button>
                    )}
                  </>
                ) : (
                  !choosing && (
                    <h2 className={cx("mx-auto max-w-xl font-extrabold leading-[1.15]", promptText.length > 70 ? "text-[length:clamp(1.25rem,5.8vw,2.25rem)]" : "text-[length:clamp(1.6rem,7.5vw,3rem)]")}>
                      {cvc?.instructions || promptText}
                    </h2>
                  )
                )}
                {choosing && <h2 className="text-4xl font-extrabold">Choose your path</h2>}
                {payload.secondary_text && !exhausted && <p className="font-semibold opacity-90">{payload.secondary_text}</p>}
                {(cvc?.scoring_rule || cvc?.tie_breaker) && (
                  <p className="glass mx-auto w-fit rounded-2xl px-4 py-2 text-sm font-semibold">
                    {[cvc.scoring_rule && `Scoring: ${cvc.scoring_rule}`, cvc.tie_breaker && `Tie-breaker: ${cvc.tie_breaker}`].filter(Boolean).join(" · ")}
                  </p>
                )}
                {payload.optional_contact_notice && <p className="glass mx-auto w-fit rounded-2xl px-4 py-2 text-sm font-semibold">{payload.optional_contact_notice}</p>}
              </div>

              {!exhausted && View && <View key={round.id} round={round} players={players} options={options} act={onAction} busy={isBusy} selfId={selfPlayerId} completion={completion} />}
            </>
          )}
        </motion.main>

        <div className="action-bar bottom-0 -mx-4 !pb-0 px-4 !pt-4 ![background:linear-gradient(transparent,var(--g2)_45%)]">
        {errorMessage && (
          <p role="alert" className="paper mb-2 rounded-2xl px-4 py-3 text-center text-sm font-bold">
            {errorMessage}
          </p>
        )}

        <footer className="safe-b flex items-center gap-2">
          <Button variant="glass" disabled={isBusy} onClick={onSkip} className={cx(!canComplete && "flex-1")}>
            <SkipForward className="h-4 w-4" aria-hidden /> Skip
          </Button>
          {onDecline && payload.optional_contact_notice && (
            <Button variant="glass" disabled={isBusy} onClick={onDecline}>
              Decline Challenge
            </Button>
          )}
          {canComplete && (
            <Button
              variant="paper"
              size="lg"
              className="flex-1"
              disabled={isBusy}
              onClick={() => {
                const text = completion.current.trim();
                onAction("complete", round.game_slug === "finish_the_sentence" && text ? { text } : {});
              }}
            >
              Next Round
            </Button>
          )}
        </footer>
        </div>
      </div>

      <Sheet open={sheet === "end"} onClose={() => setSheet(null)} title="End the session?">
        <p className="mb-4 text-soft">Scores are saved to history.</p>
        <div className="grid gap-2">
          <Button variant="danger" size="lg" onClick={() => { setSheet(null); onFinish?.(); }}>
            Yes, show the results
          </Button>
          <Button variant="secondary" onClick={() => setSheet(null)}>
            Keep playing
          </Button>
        </div>
      </Sheet>

      <Sheet open={sheet === "menu"} onClose={() => setSheet(null)} title="Options">
        <div className="grid gap-2">
          {onOpenRoom && (
            <Button variant="secondary" onClick={() => { setSheet(null); onOpenRoom(); }}>
              <QrCode className="h-5 w-5" aria-hidden /> Room code for other phones
            </Button>
          )}
          {onPlaytestRate && payload.template_id != null && (
            <Button variant="secondary" disabled={ratedRound === round.id} onClick={() => { setRatedRound(round.id); onPlaytestRate(true); }}>
              <ThumbsUp className="h-5 w-5" aria-hidden /> {ratedRound === round.id ? "Thanks!" : "Great card"}
            </Button>
          )}
          {onReport && (
            <Button variant="secondary" onClick={() => setSheet("report")}>
              <Flag className="h-5 w-5" aria-hidden /> Report this card
            </Button>
          )}
        </div>
      </Sheet>

      <Sheet open={sheet === "report"} onClose={() => setSheet(null)} title="What's wrong with it?">
        <div className="grid gap-2">
          {REPORT_REASONS.map((reason) => (
            <Button key={reason} variant="secondary" onClick={() => { onReport?.(reason); setSheet(null); }}>
              {reason}
            </Button>
          ))}
        </div>
      </Sheet>

      {onUpdateMoods && <MoodSheet open={sheet === "mood"} onClose={() => setSheet(null)} session={session} onApply={onUpdateMoods} />}
    </div>
  );
}

function Tag({ children, strong }: { children: React.ReactNode; strong?: boolean }) {
  return <span className={cx("rounded-full px-3 py-1", strong ? "paper" : "glass")}>{children}</span>;
}

function PlayerStrip({ players, activeId }: { players: SessionPlayer[]; activeId: string | null }) {
  const short = shortNames(players);
  return (
    <ul aria-label="Scores" className="mx-auto mt-2 flex w-full max-w-md justify-center gap-1 overflow-x-auto py-1 [scrollbar-width:none]">
      {players.map((p) => (
        <li key={p.id} className={cx("flex min-w-12 max-w-24 flex-1 basis-0 flex-col items-center gap-0.5 transition-transform", p.id === activeId ? "scale-110" : activeId && "opacity-70")}>
          <span className={cx("rounded-full p-0.5", p.id === activeId && "paper")}>
            <Avatar name={p.display_name} size={36} />
          </span>
          <span className="w-full truncate text-center text-[10px] font-bold">{short[p.id]}</span>
          <span className="text-xs font-extrabold tabular-nums">{p.score}</span>
        </li>
      ))}
    </ul>
  );
}

function MoodSheet({
  open,
  onClose,
  session,
  onApply,
}: {
  open: boolean;
  onClose: () => void;
  session: GameSessionSnapshot;
  onApply: (mode: MoodMode, moods: string[]) => void;
}) {
  const current = session.selected_moods?.length ? session.selected_moods : ["funny"];
  const [mode, setMode] = useState<MoodMode>(session.mood_mode || "mix");
  const [moods, setMoods] = useState<string[]>(current);

  useEffect(() => {
    if (!open) return;
    setMode(session.mood_mode || "mix");
    setMoods(session.selected_moods?.length ? session.selected_moods : ["funny"]);
  }, [open, session.mood_mode, session.selected_moods]);

  const toggle = (id: string) => {
    if (mode === "single") return setMoods([id]);
    setMoods((prev) => (prev.includes(id) ? (prev.length > 1 ? prev.filter((m) => m !== id) : prev) : [...prev, id]));
  };

  return (
    <Sheet open={open} onClose={onClose} title="Change the vibe">
      <div className="mb-4 flex gap-2">
        {(["single", "mix", "surprise"] as MoodMode[]).map((m) => (
          <Chip key={m} selected={mode === m} onClick={() => setMode(m)} className="flex-1 justify-center capitalize">
            {m}
          </Chip>
        ))}
      </div>
      {mode !== "surprise" && (
        <div className="mb-4">
          <MoodGrid moods={MOOD_CATALOGUE.filter((m) => !m.adultOnly || session.maturity_mode === "adult")} selected={moods} onPick={toggle} idle="bg-raised/60" />
        </div>
      )}
      <Button size="lg" className="w-full" onClick={() => { onApply(mode, mode === "surprise" ? [] : moods); onClose(); }}>
        Apply Vibes
      </Button>
    </Sheet>
  );
}

function Paused({ session, onResume, onFinish }: GameplayStageProps) {
  return (
    <div className="mx-auto flex min-h-dvh max-w-md flex-col items-center justify-center gap-5 px-6 text-center">
      {session.current_game_slug && <GameEmblem slug={session.current_game_slug} size="lg" />}
      <h1 className="text-4xl font-extrabold">Session Paused</h1>
      <p className="text-soft">Round {session.current_round_number} is waiting for you.</p>
      {onResume && (
        <Button size="lg" className="w-full" onClick={onResume}>
          <Play className="h-5 w-5" aria-hidden /> Resume
        </Button>
      )}
      {onFinish && (
        <Button variant="secondary" className="w-full" onClick={onFinish}>
          End Session
        </Button>
      )}
    </div>
  );
}

function Results({ session, onReplay }: GameplayStageProps) {
  const ranked = [...(session.players || [])].sort((a, b) => b.score - a.score || a.seat_order - b.seat_order);
  // Second, first, third: the winner stands in the middle.
  const podium = [ranked[1], ranked[0], ranked[2]].filter(Boolean);
  const short = shortNames(session.players || []);

  useEffect(() => {
    feedback("win");
  }, []);

  return (
    <div className="relative mx-auto flex min-h-dvh max-w-md flex-col justify-center gap-6 overflow-hidden px-5 py-8">
      <div aria-hidden className="pointer-events-none fixed inset-0">
        {Array.from({ length: 28 }, (_, i) => (
          <span
            key={i}
            className="absolute top-0 h-3 w-2 rounded-sm"
            style={{
              left: `${(i * 37) % 100}%`,
              background: ["#ff6b95", "#ffc15e", "#4be0a0", "#6fc8ff", "#b794ff"][i % 5],
              animation: `confetti-fall ${2.4 + (i % 5) * 0.4}s ${(i % 7) * 0.12}s ease-in forwards`,
              transform: "translateY(-10vh)",
            }}
          />
        ))}
      </div>
      <div className="text-center">
        <h1 className="text-4xl font-extrabold">Session Complete</h1>
        <p className="text-soft">
          That&apos;s a wrap after {session.current_round_number} {session.current_round_number === 1 ? "round" : "rounds"}.
        </p>
      </div>
      <ol className="flex items-end justify-center gap-3">
        {podium.map((p) => {
          const place = ranked.indexOf(p) + 1;
          return (
            <motion.li key={p.id} initial={{ y: 40, opacity: 0 }} animate={{ y: 0, opacity: 1 }} transition={{ delay: (3 - place) * 0.12 }} className="flex w-24 flex-col items-center gap-1">
              <Avatar name={p.display_name} size={place === 1 ? 72 : 52} />
              <span className="w-full break-words text-center font-extrabold leading-tight">{short[p.id]}</span>
              <span className={cx("flex w-full flex-col items-center rounded-t-3xl pt-2 font-extrabold", place === 1 ? "h-28 bg-brand text-onbrand" : place === 2 ? "h-20 bg-raised" : "h-14 bg-surface")}>
                <span className="text-2xl">{place}</span>
                <span className="text-xs">{p.score} pts</span>
              </span>
            </motion.li>
          );
        })}
      </ol>
      {ranked.length > 3 && (
        <ol start={4} className="space-y-2">
          {ranked.slice(3).map((p, i) => (
            <li key={p.id} className="flex items-center gap-3 rounded-2xl bg-surface px-4 py-2">
              <span className="w-6 font-bold text-soft">{i + 4}</span>
              <Avatar name={p.display_name} size={32} />
              <span className="flex-1 font-bold">{p.display_name}</span>
              <span className="font-extrabold tabular-nums">{p.score} pts</span>
            </li>
          ))}
        </ol>
      )}
      <div className="relative grid gap-2">
        {onReplay && (
          <Button size="lg" onClick={onReplay}>
            <RotateCcw className="h-5 w-5" aria-hidden /> Play Again
          </Button>
        )}
        <ButtonLink href="/home" variant="secondary">
          Back Home
        </ButtonLink>
      </div>
    </div>
  );
}
