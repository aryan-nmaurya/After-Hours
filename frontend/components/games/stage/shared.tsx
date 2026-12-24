"use client";

import { Check } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Avatar, cx } from "@/components/ui";
import { feedback } from "@/lib/feedback";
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
  /** Finish the Sentence keeps its typed ending here so "Next Round" can send it. */
  completion: React.RefObject<string>;
}

export const playerName = (players: SessionPlayer[], id: string | null | undefined) =>
  players.find((p) => p.id === id)?.display_name ?? "Player";

/**
 * One phone, many private votes: tracks who is holding it and moves on after each vote.
 * On a member's own phone the voter is fixed.
 */
export function useVoters(players: SessionPlayer[], selfId: string | null | undefined, excludeId?: string | null) {
  const eligible = players.filter((p) => p.id !== excludeId);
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

export function VoterStrip({ voters, selfId, label }: { voters: ReturnType<typeof useVoters>; selfId?: string | null; label: string }) {
  if (selfId) {
    return <p className="text-center text-sm font-bold opacity-90">{voters.finished ? "Your vote is in" : "Your vote is private"}</p>;
  }
  if (voters.finished) return <p role="status" className="text-center text-lg font-extrabold">Everyone&apos;s in</p>;
  return (
    <div className="space-y-2">
      <p role="status" className="text-center text-sm font-bold">
        {label}: <span className="text-lg font-extrabold">{voters.eligible.find((p) => p.id === voters.voterId)?.display_name}</span>
      </p>
      <div className="mx-auto flex w-fit max-w-full gap-2 overflow-x-auto p-1 [scrollbar-width:none]">
        {voters.eligible.map((p) => (
          <button
            key={p.id}
            type="button"
            aria-pressed={p.id === voters.voterId}
            onClick={() => voters.select(p.id)}
            className={cx("tap flex min-h-11 shrink-0 items-center gap-1.5 rounded-full py-1 pl-1 pr-3 text-sm font-bold", p.id === voters.voterId ? "glass-on" : "glass opacity-80")}
          >
            <Avatar name={p.display_name} size={32} />
            {p.display_name}
            {voters.done.includes(p.id) && <Check aria-label="voted" className="h-4 w-4" />}
          </button>
        ))}
      </div>
    </div>
  );
}

/** Seconds left, anchored to the server deadline so a reload does not restart the clock. */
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
    const interval = setInterval(tick, 200);
    return () => clearInterval(interval);
  }, [running, total, round.deadline_at]);

  return left;
}

export function TimerRing({ total, left }: { total: number; left: number | null }) {
  const shown = left ?? total;
  const fraction = total ? shown / total : 0;
  return (
    <div className="relative mx-auto h-44 w-44" role="timer" aria-label={`${shown} seconds`}>
      <svg viewBox="0 0 100 100" className="h-full w-full -rotate-90">
        <circle cx="50" cy="50" r="44" fill="none" stroke="currentColor" strokeOpacity="0.2" strokeWidth="9" />
        <circle
          cx="50"
          cy="50"
          r="44"
          fill="none"
          stroke="currentColor"
          strokeWidth="9"
          strokeLinecap="round"
          strokeDasharray={276.5}
          strokeDashoffset={276.5 * (1 - fraction)}
          className="transition-[stroke-dashoffset] duration-1000 ease-linear"
        />
      </svg>
      <span className="absolute inset-0 flex items-center justify-center text-7xl font-extrabold tabular-nums [font-family:var(--font-display)]">
        {shown === 0 ? "0!" : shown}
      </span>
    </div>
  );
}
