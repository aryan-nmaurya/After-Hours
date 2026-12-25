"use client";

import { motion } from "motion/react";
import { ArrowRight, Crown, Flame, HeartHandshake, Sparkles, Users, Vote } from "lucide-react";
import { useEffect } from "react";
import { Avatar, cx } from "@/components/ui";
import { computeTurnInfo, type TurnInfo } from "@/lib/turn";
import type { SessionPlayer } from "@/lib/types";

export { computeTurnInfo, type TurnInfo };

/** High-visibility player turn banner shown above the card on every game. */
export function TurnBanner({
  info,
  players,
  compact = false,
}: {
  info: TurnInfo;
  players: SessionPlayer[];
  compact?: boolean;
}) {
  return (
    <div
      data-testid="turn-banner"
      className={cx(
        "glass mx-auto flex w-full max-w-lg items-center gap-3 rounded-3xl px-4 py-2.5 text-left",
        info.isYourTurn && info.mode === "individual" && "ring-2 ring-[var(--on)]"
      )}
      style={{
        borderLeft: `6px solid ${info.accent}`,
      }}
    >
      {info.mode === "pair" && info.active && info.target ? (
        <div className="flex shrink-0 -space-x-3">
          <Avatar name={info.active.display_name} size={compact ? 40 : 48} ringColor="#1b0d2b" />
          <Avatar name={info.target.display_name} size={compact ? 40 : 48} ringColor="#1b0d2b" />
        </div>
      ) : info.active ? (
        <Avatar name={info.active.display_name} size={compact ? 44 : 52} ringColor={info.accent} />
      ) : (
        <span
          aria-hidden
          className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full text-[#1b0d2b]"
          style={{ background: info.accent }}
        >
          {info.mode === "couple_vs_couple" ? (
            <HeartHandshake className="h-6 w-6" />
          ) : info.mode === "voting" ? (
            <Vote className="h-6 w-6" />
          ) : (
            <Users className="h-6 w-6" />
          )}
        </span>
      )}

      <div className="min-w-0 flex-1">
        <p className="flex items-center gap-1.5 text-[11px] font-black uppercase tracking-[0.12em]">
          <span
            aria-hidden
            className="inline-block h-2.5 w-2.5 rounded-full"
            style={{ background: info.accent }}
          />
          <span className="truncate">{info.eyebrow}</span>
        </p>
        <p className="truncate text-xl font-extrabold leading-tight [font-family:var(--font-display)]">
          {info.headline}
        </p>
        <p className="truncate text-xs font-semibold opacity-90">{info.instruction}</p>
      </div>

      {info.mode === "group" && players.length > 0 && (
        <div className="hidden -space-x-2 sm:flex" aria-hidden>
          {players.slice(0, 4).map((p) => (
            <Avatar key={p.id} name={p.display_name} size={28} ringColor="rgba(0,0,0,0.35)" />
          ))}
        </div>
      )}
      {info.isYourTurn && info.mode === "individual" && (
        <span className="paper shrink-0 rounded-full px-2.5 py-1 text-[10px] font-black uppercase tracking-wider">
          YOU
        </span>
      )}
    </div>
  );
}

/** Snappy, skippable interstitial shown when a new round or active player begins. */
export function TurnSplash({
  info,
  roundNumber,
  gameName,
  onDone,
}: {
  info: TurnInfo;
  roundNumber: number;
  gameName: string;
  onDone: () => void;
}) {
  useEffect(() => {
    const id = setTimeout(onDone, 1150);
    return () => clearTimeout(id);
  }, [onDone]);

  return (
    <motion.button
      type="button"
      onClick={onDone}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.16 }}
      aria-label={`${info.splashTitle}. Tap to start.`}
      className="fixed inset-0 z-40 flex flex-col items-center justify-center gap-5 p-6 text-center backdrop-blur-md"
      style={{ background: "rgba(18, 10, 32, 0.88)", color: "#ffffff" }}
    >
      <motion.span
        initial={{ scale: 0.7, y: 12 }}
        animate={{ scale: 1, y: 0 }}
        transition={{ type: "spring", stiffness: 360, damping: 22 }}
        className="flex items-center gap-2 rounded-full px-4 py-1.5 text-xs font-black uppercase tracking-[0.14em]"
        style={{ background: info.accent, color: "#1b0d2b" }}
      >
        <Sparkles className="h-3.5 w-3.5" aria-hidden />
        Round {roundNumber} · {gameName}
      </motion.span>

      <motion.div
        initial={{ scale: 0.55, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ type: "spring", stiffness: 320, damping: 18, delay: 0.05 }}
        className="flex items-center justify-center -space-x-4"
      >
        {info.mode === "pair" && info.active && info.target ? (
          <>
            <Avatar name={info.active.display_name} size={96} ringColor="#120a20" />
            <Avatar name={info.target.display_name} size={96} ringColor="#120a20" />
          </>
        ) : info.active ? (
          <Avatar name={info.active.display_name} size={112} ringColor={info.accent} />
        ) : (
          <span
            className="flex h-28 w-28 items-center justify-center rounded-full text-[#1b0d2b]"
            style={{ background: info.accent }}
          >
            {info.mode === "couple_vs_couple" ? (
              <Crown className="h-14 w-14" />
            ) : info.mode === "voting" ? (
              <Vote className="h-14 w-14" />
            ) : info.mode === "individual" ? (
              <Flame className="h-14 w-14" />
            ) : (
              <Users className="h-14 w-14" />
            )}
          </span>
        )}
      </motion.div>

      <motion.div
        initial={{ y: 16, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.18, delay: 0.08 }}
        className="space-y-1.5"
      >
        <h2 className="text-4xl font-extrabold leading-tight sm:text-5xl [font-family:var(--font-display)]">
          {info.splashTitle}
        </h2>
        <p className="text-base font-semibold opacity-85">{info.splashSub}</p>
      </motion.div>

      <span className="mt-4 inline-flex items-center gap-1.5 rounded-full bg-white/15 px-4 py-1.5 text-xs font-bold opacity-80">
        Tap to skip <ArrowRight className="h-3.5 w-3.5" aria-hidden />
      </span>
    </motion.button>
  );
}

/** Visually highlights ___ blanks inside Finish the Sentence prompts. */
export function HighlightBlankText({ text }: { text: string }) {
  const parts = text.split(/(_{2,}|\.{3,}|…)/g);
  if (parts.length <= 1) return <>{text}</>;
  return (
    <>
      {parts.map((part, i) =>
        /^(_{2,}|\.{3,}|…)$/.test(part) ? (
          <span
            key={i}
            aria-label="blank"
            className="mx-1 inline-block min-w-24 rounded-2xl border-b-4 border-current bg-white/20 px-3 py-0.5 align-baseline"
          >
            &nbsp;&nbsp;&nbsp;&nbsp;
          </span>
        ) : (
          <span key={i}>{part}</span>
        )
      )}
    </>
  );
}
