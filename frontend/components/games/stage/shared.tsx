"use client";

import { Check, Clock } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Avatar, cx, playerColor } from "@/components/ui";
import { feedback } from "@/lib/feedback";
import { shortNames } from "@/lib/names";
import type { GameRoundPublic, SessionPlayer } from "@/lib/types";

export type Act = (actionType: string, payload?: Record<string, unknown>, actorId?: string | null) => void;

export interface GameViewProps {
  round: GameRoundPublic;
  players: SessionPlayer[];
  options: string[];
  act: Act;
  busy: boolean;
  /** Set on a room member's own phone: they can only act as themselves. */
  selfId?: string | null;
  /** True when the current device is the host (controls reveals/advances in multi-phone). */
  isHost?: boolean;
  /** Brief instant feedback banner (e.g. This or That pick confirmation). */
  onQuickFeedback?: (msg: string) => void;
  /** Finish the Sentence keeps its typed ending here so "Next Round" can send it. */
  completion: React.RefObject<string>;
}

export const playerName = (players: SessionPlayer[], id: string | null | undefined) =>
  players.find((p) => p.id === id)?.display_name ?? "Player";

/**
 * Tracks private votes on one phone (rotating through voters) or locks to selfId on multi-phone.
 */
export function useVoters(players: SessionPlayer[], selfId: string | null | undefined, excludeId?: string | null) {
  const short = shortNames(players);
  const eligible = players.filter((p) => p.id !== excludeId).map((p) => ({ ...p, display_name: short[p.id] }));
  const [done, setDone] = useState<string[]>([]);
  const [chosen, setChosen] = useState<string | null>(null);
  const next = eligible.find((p) => !done.includes(p.id));
  const voterId = selfId ?? chosen ?? next?.id ?? eligible[0]?.id ?? null;

  return {
    eligible,
    done,
    voterId,
    finished: selfId ? done.includes(selfId) : done.length >= eligible.length,
    select: setChosen,
    record: () => {
      if (!voterId) return;
      feedback("lock");
      setDone((d) => (d.includes(voterId) ? d : [...d, voterId]));
      setChosen(null);
    },
  };
}

/** Shows clear vote progress, who is voting next, and whether local player has locked in. */
export function VoterStrip({
  voters,
  selfId,
  label,
  serverVoteCount,
}: {
  voters: ReturnType<typeof useVoters>;
  selfId?: string | null;
  label: string;
  serverVoteCount?: number;
}) {
  const total = voters.eligible.length;
  const count = typeof serverVoteCount === "number" ? Math.max(serverVoteCount, voters.done.length) : voters.done.length;
  const pct = total > 0 ? Math.min(100, Math.round((count / total) * 100)) : 0;

  if (selfId) {
    return (
      <div className="glass mx-auto w-full max-w-sm space-y-2 rounded-2xl px-4 py-3 text-center">
        <div className="flex items-center justify-between gap-2 text-xs font-extrabold">
          <span className="inline-flex items-center gap-1.5">
            {voters.finished ? (
              <>
                <Check className="h-4 w-4" aria-hidden /> Your vote is locked!
              </>
            ) : (
              "Your vote is private"
            )}
          </span>
          <span className="tabular-nums opacity-90">
            {count} of {total} voted
          </span>
        </div>
        <div className="h-2 w-full overflow-hidden rounded-full bg-white/15">
          <div className="h-full rounded-full bg-current transition-all duration-300" style={{ width: `${pct}%` }} />
        </div>
        {voters.finished && count < total && (
          <p className="inline-flex items-center gap-1 text-xs font-semibold opacity-85">
            <Clock className="h-3.5 w-3.5" aria-hidden /> Waiting for {total - count} more {total - count === 1 ? "player" : "players"}…
          </p>
        )}
      </div>
    );
  }

  if (voters.finished) {
    return (
      <p role="status" className="paper mx-auto w-fit rounded-full px-5 py-1.5 text-center text-sm font-extrabold">
        Everyone&apos;s in! ({total}/{total})
      </p>
    );
  }

  const current = voters.eligible.find((p) => p.id === voters.voterId);
  return (
    <div className="space-y-2.5">
      <div className="mx-auto flex max-w-sm items-center justify-between gap-2 text-xs font-bold opacity-90">
        <span>
          {label}: <strong className="text-sm font-extrabold">{current?.display_name}</strong>
        </span>
        <span className="tabular-nums">
          {count}/{total} done
        </span>
      </div>
      <div className="mx-auto h-1.5 max-w-sm overflow-hidden rounded-full bg-white/15">
        <div className="h-full rounded-full bg-current transition-all duration-300" style={{ width: `${pct}%` }} />
      </div>
      <div className="flex flex-wrap justify-center gap-2">
        {voters.eligible.map((p) => {
          const isCurrent = p.id === voters.voterId;
          const isDone = voters.done.includes(p.id);
          return (
            <button
              key={p.id}
              type="button"
              aria-pressed={isCurrent}
              aria-label={isDone ? `${p.display_name}, voted` : p.display_name}
              onClick={() => voters.select(p.id)}
              className={cx(
                "tap relative flex flex-col items-center gap-0.5 rounded-2xl p-1.5 transition-all",
                isCurrent ? "paper scale-105" : isDone ? "opacity-65" : "glass opacity-85"
              )}
            >
              <Avatar name={p.display_name} size={36} ringColor={isCurrent ? playerColor(p.display_name) : undefined} />
              <span className="max-w-14 truncate text-[10px] font-bold">{p.display_name}</span>
              {isDone && (
                <span className="paper absolute -right-1 -top-1 flex h-5 w-5 items-center justify-center rounded-full shadow">
                  <Check aria-hidden className="h-3.5 w-3.5" />
                </span>
              )}
            </button>
          );
        })}
      </div>
    </div>
  );
}

/** Clear step indicator for multi-phase games (Two Truths, Friendship Test). */
export function StepPills({ steps, current }: { steps: string[]; current: number }) {
  return (
    <ol className="mx-auto flex w-fit items-center gap-1.5" aria-label="Round steps">
      {steps.map((step, i) => (
        <li
          key={step}
          aria-current={i === current ? "step" : undefined}
          className={cx(
            "rounded-full px-3 py-1 text-[11px] font-extrabold transition-all",
            i === current ? "paper scale-105" : i < current ? "glass-on" : "glass opacity-65"
          )}
        >
          {i + 1}. {step}
        </li>
      ))}
    </ol>
  );
}

/** Seconds left, anchored to the server deadline so a reload or phone lock does not restart the clock. */
export function useCountdown(round: GameRoundPublic, running: boolean): number | null {
  const total = Number(round.public_state.timer_seconds || 0);
  const [left, setLeft] = useState<number | null>(null);
  const announced = useRef(false);

  useEffect(() => {
    if (!running || !total) {
      setLeft(null);
      announced.current = false;
      return;
    }
    const deadline = round.deadline_at ? Date.parse(round.deadline_at) : Date.now() + total * 1000;
    let last = -1;
    const tick = () => {
      const value = Math.max(0, Math.min(total, Math.ceil((deadline - Date.now()) / 1000)));
      if (value === last) return;
      last = value;
      setLeft(value);
      if (value === 0 && !announced.current) {
        announced.current = true;
        feedback("timeup");
      } else if (value > 0 && value <= 3) {
        feedback("tick");
      }
    };
    tick();
    const interval = setInterval(tick, 150);
    return () => clearInterval(interval);
  }, [running, total, round.deadline_at]);

  return left;
}

export function TimerRing({ total, left }: { total: number; left: number | null }) {
  const shown = left ?? total;
  const fraction = total ? shown / total : 0;
  const urgent = left !== null && left <= 3 && left > 0;
  const ended = left === 0;
  return (
    <div
      className={cx("relative mx-auto size-[min(11.5rem,20vh)] transition-transform", urgent && "scale-105")}
      role="timer"
      aria-label={`${shown} seconds`}
    >
      <svg viewBox="0 0 100 100" className="h-full w-full -rotate-90">
        <circle cx="50" cy="50" r="44" fill="none" stroke="currentColor" strokeOpacity="0.2" strokeWidth="10" />
        <circle
          cx="50"
          cy="50"
          r="44"
          fill="none"
          stroke={ended ? "#ff5d73" : urgent ? "#ffc15e" : "currentColor"}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={276.5}
          strokeDashoffset={276.5 * (1 - fraction)}
          className="transition-[stroke-dashoffset] duration-300 ease-linear"
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-[length:min(4.2rem,8vh)] font-extrabold leading-none tabular-nums [font-family:var(--font-display)]">
          {ended ? "0!" : shown}
        </span>
        {ended && <span className="mt-1 text-[10px] font-black uppercase tracking-widest">Time&apos;s up</span>}
      </div>
    </div>
  );
}
