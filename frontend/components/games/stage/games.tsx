"use client";

import { motion } from "motion/react";
import { Check, Clock, Crown, Flame, Heart, MessageCircleQuestion, Play, ThumbsDown, ThumbsUp, Minus, X, Zap } from "lucide-react";
import { useEffect, useState } from "react";
import { Avatar, Button, cx, playerColor } from "@/components/ui";
import { feedback } from "@/lib/feedback";
import { shortNames } from "@/lib/names";
import { StepPills, TimerRing, VoterStrip, playerName, useCountdown, useVoters, type GameViewProps } from "./shared";

const reveals = (n: number) => `${n} ${n === 1 ? "vote" : "votes"}`;

function RevealButton({
  label,
  count,
  busy,
  onClick,
  isHost = true,
  selfId,
}: {
  label: string;
  count: number;
  busy: boolean;
  onClick: () => void;
  isHost?: boolean;
  selfId?: string | null;
}) {
  if (selfId && !isHost) {
    return (
      <p className="glass mx-auto w-fit rounded-full px-4 py-2 text-xs font-bold">
        Waiting for the host to reveal ({count} in)
      </p>
    );
  }
  return (
    <Button
      variant="paper"
      size="lg"
      className="w-full"
      disabled={busy || count === 0}
      onClick={() => {
        feedback("reveal");
        onClick();
      }}
    >
      {label} ({count})
    </Button>
  );
}

function Stamp({ children }: { children: React.ReactNode }) {
  return (
    <motion.p
      initial={{ scale: 1.7, rotate: -12, opacity: 0 }}
      animate={{ scale: 1, rotate: -3, opacity: 1 }}
      transition={{ type: "spring", stiffness: 420, damping: 18 }}
      className="paper mx-auto w-fit rounded-3xl px-7 py-3.5 text-3xl font-extrabold shadow-lg [font-family:var(--font-display)]"
    >
      {children}
    </motion.p>
  );
}

function TruthOrDare({ round, players, act, busy, selfId }: GameViewProps) {
  if (round.status !== "SELECTING") return null;
  const active = players.find((p) => p.id === round.active_player_id);
  const locked = Boolean(selfId && round.active_player_id && selfId !== round.active_player_id);
  if (locked) {
    return (
      <div className="glass mx-auto flex w-full max-w-sm flex-col items-center gap-2 rounded-3xl p-6 text-center">
        <Clock className="h-8 w-8 opacity-85" aria-hidden />
        <p className="text-lg font-extrabold">Waiting for {active?.display_name ?? "them"}…</p>
        <p className="text-xs font-semibold opacity-80">They are choosing Truth or Dare.</p>
      </div>
    );
  }
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      <button
        type="button"
        aria-label="Truth"
        disabled={busy}
        onClick={() => {
          feedback("reveal");
          act("choose_kind", { kind: "truth" }, round.active_player_id);
        }}
        className="lip paper flex min-h-40 flex-col items-center justify-center gap-2 rounded-[2rem] p-4 disabled:opacity-50"
      >
        <MessageCircleQuestion className="h-10 w-10" aria-hidden />
        <span className="text-4xl font-extrabold uppercase [font-family:var(--font-display)]">Truth</span>
        <span className="text-xs font-bold opacity-80">Answer honestly out loud</span>
      </button>
      <button
        type="button"
        aria-label="Dare"
        disabled={busy}
        onClick={() => {
          feedback("reveal");
          act("choose_kind", { kind: "dare" }, round.active_player_id);
        }}
        className="lip glass-on flex min-h-40 flex-col items-center justify-center gap-2 rounded-[2rem] p-4 disabled:opacity-50"
      >
        <Flame className="h-10 w-10" aria-hidden />
        <span className="text-4xl font-extrabold uppercase [font-family:var(--font-display)]">Dare</span>
        <span className="text-xs font-bold opacity-90">Do it right now</span>
      </button>
    </div>
  );
}

function NeverHaveIEver({ round, players, act, busy, selfId, isHost = true }: GameViewProps) {
  const voters = useVoters(players, selfId);
  const s = round.public_state;
  const responseCount = Number(s.response_count || 0);
  if (round.status === "REVEAL") {
    const bars = [
      { label: "I Have", n: Number(s.have_count || 0) },
      { label: "Never", n: Number(s.never_count || 0) },
      { label: "Pass", n: Number(s.pass_count || 0) },
    ];
    const max = Math.max(1, ...bars.map((b) => b.n));
    return (
      <div className="flex h-48 items-end justify-center gap-4">
        {bars.map((b) => (
          <div key={b.label} className="flex h-full w-24 flex-col items-center justify-end gap-1.5">
            <span className="text-4xl font-extrabold tabular-nums">{b.n}</span>
            <motion.div
              initial={{ height: 0 }}
              animate={{ height: `${Math.max(10, (b.n / max) * 100)}%` }}
              transition={{ type: "spring", stiffness: 280, damping: 24 }}
              className="paper w-full rounded-t-2xl"
            />
            <span className="text-sm font-extrabold">{b.label}</span>
          </div>
        ))}
      </div>
    );
  }
  const choices = [
    { id: "have", label: "Have", sub: "I did it", icon: ThumbsUp, cls: "paper" },
    { id: "never", label: "Never", sub: "Not me", icon: ThumbsDown, cls: "paper" },
    { id: "pass", label: "Pass", sub: "Skip vote", icon: Minus, cls: "glass" },
  ] as const;
  return (
    <div className="space-y-4">
      <VoterStrip voters={voters} selfId={selfId} label="Secret answer from" serverVoteCount={responseCount} />
      {!voters.finished && (
        <div className="grid grid-cols-3 gap-2.5">
          {choices.map(({ id, label, sub, icon: Icon, cls }) => (
            <button
              key={id}
              type="button"
              aria-label={label}
              disabled={busy}
              onClick={() => {
                act("submit_response", { choice: id }, voters.voterId);
                voters.record();
              }}
              className={cx("lip flex min-h-24 w-full flex-col items-center justify-center gap-1 rounded-3xl px-2 py-3", cls)}
            >
              <Icon className="h-5 w-5" aria-hidden />
              <span className="text-lg font-extrabold">{label}</span>
              <span className="text-[10px] font-bold opacity-75">{sub}</span>
            </button>
          ))}
        </div>
      )}
      <RevealButton label="Reveal Totals" count={responseCount} busy={busy} onClick={() => act("reveal")} isHost={isHost} selfId={selfId} />
    </div>
  );
}

function MostLikelyTo({ round, players, act, busy, selfId, isHost = true }: GameViewProps) {
  const voters = useVoters(players, selfId);
  const voteCount = Number(round.public_state.vote_count || 0);
  if (round.status === "REVEAL") {
    const winners = (round.public_state.winner_ids as string[]) || [];
    const tally = (round.public_state.tally as Record<string, number>) || {};
    const sorted = [...players].sort((a, b) => (tally[b.id] || 0) - (tally[a.id] || 0));
    return (
      <div className="space-y-5">
        <div className="flex flex-wrap justify-center gap-6">
          {winners.length === 0 && <Stamp>No votes</Stamp>}
          {winners.map((id) => (
            <motion.div
              key={id}
              initial={{ scale: 0.4 }}
              animate={{ scale: 1 }}
              transition={{ type: "spring", stiffness: 300, damping: 14 }}
              className="flex flex-col items-center gap-1.5"
            >
              <Crown className="h-10 w-10" aria-hidden />
              <Avatar name={playerName(players, id)} size={96} ringColor={playerColor(playerName(players, id))} />
              <span className="text-2xl font-extrabold">{playerName(players, id)}</span>
              <span className="paper rounded-full px-3 py-0.5 text-xs font-extrabold">{reveals(tally[id] || 0)}</span>
            </motion.div>
          ))}
        </div>
        {sorted.some((p) => (tally[p.id] || 0) > 0) && (
          <ul className="glass mx-auto max-w-sm space-y-1.5 rounded-3xl p-3 text-sm font-bold">
            {sorted.map((p) => {
              const votes = tally[p.id] || 0;
              return (
                <li key={p.id} className="flex items-center gap-2.5">
                  <Avatar name={p.display_name} size={28} />
                  <span className="min-w-0 flex-1 truncate">{p.display_name}</span>
                  <span className="tabular-nums opacity-90">{reveals(votes)}</span>
                </li>
              );
            })}
          </ul>
        )}
      </div>
    );
  }
  return (
    <div className="space-y-4">
      <VoterStrip voters={voters} selfId={selfId} label="Secret vote from" serverVoteCount={voteCount} />
      {!voters.finished && (
        <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3">
          {players.map((p) => (
            <button
              key={p.id}
              type="button"
              aria-label={`Nominate ${p.display_name}`}
              disabled={busy}
              onClick={() => {
                act("submit_vote", { target_player_id: p.id }, voters.voterId);
                voters.record();
              }}
              className="lip glass flex min-w-0 flex-col items-center gap-1.5 rounded-3xl px-2 py-3.5 text-sm font-extrabold"
            >
              <Avatar name={p.display_name} size={52} ringColor={playerColor(p.display_name)} />
              <span className="w-full break-words leading-tight">{shortNames(players)[p.id]}</span>
            </button>
          ))}
        </div>
      )}
      <RevealButton label="Reveal Votes" count={voteCount} busy={busy} onClick={() => act("reveal")} isHost={isHost} selfId={selfId} />
    </div>
  );
}

function WouldYouRather({ round, players, options, act, busy, selfId, isHost = true }: GameViewProps) {
  const voters = useVoters(players, selfId);
  const revealed = round.status === "REVEAL";
  const voteCount = Number(round.public_state.vote_count || 0);
  return (
    <div className="space-y-4">
      {!revealed && <VoterStrip voters={voters} selfId={selfId} label="Secret pick from" serverVoteCount={voteCount} />}
      <div className="space-y-3">
        {options.slice(0, 2).map((opt, i) => {
          const code = i === 0 ? "A" : "B";
          const pct = Number(round.public_state[i === 0 ? "pct_a" : "pct_b"] || 0);
          return (
            <button
              key={code}
              type="button"
              disabled={busy || revealed || voters.finished}
              onClick={() => {
                act("cast_choice", { option: code }, voters.voterId);
                voters.record();
              }}
              className={cx(
                "relative flex min-h-24 w-full items-center gap-3.5 overflow-hidden rounded-3xl px-5 py-4 text-left text-xl font-extrabold",
                i === 0 ? "paper" : "glass-on",
                !revealed && "lip",
                !revealed && voters.finished && "opacity-65"
              )}
            >
              {revealed && (
                <motion.span
                  aria-hidden
                  initial={{ width: 0 }}
                  animate={{ width: `${pct}%` }}
                  transition={{ duration: 0.45, ease: "easeOut" }}
                  className="absolute inset-y-0 left-0 bg-current opacity-20"
                />
              )}
              <span className="relative flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-current/15 text-sm font-black">
                {code}
              </span>
              <span className="relative flex-1 leading-snug">{opt}</span>
              {revealed && <span className="relative text-3xl tabular-nums">{pct}%</span>}
            </button>
          );
        })}
      </div>
      {!revealed && <RevealButton label="Reveal Split" count={voteCount} busy={busy} onClick={() => act("reveal")} isHost={isHost} selfId={selfId} />}
    </div>
  );
}

function ThisOrThat({ round, players, options, act, busy, selfId, onQuickFeedback }: GameViewProps) {
  const locked = Boolean(selfId && round.active_player_id && selfId !== round.active_player_id);
  const active = players.find((p) => p.id === round.active_player_id);
  if (locked) {
    return (
      <div className="glass mx-auto flex w-full max-w-sm flex-col items-center gap-2 rounded-3xl p-6 text-center">
        <Clock className="h-8 w-8 opacity-85" aria-hidden />
        <p className="text-lg font-extrabold">{active?.display_name ?? "Player"} is picking…</p>
        <p className="text-xs font-semibold opacity-80">{options.slice(0, 2).join("  or  ")}</p>
      </div>
    );
  }
  return (
    <div className="relative grid grid-cols-2 gap-3">
      {options.slice(0, 2).map((opt, i) => (
        <motion.button
          key={i}
          type="button"
          disabled={busy}
          initial={{ x: i === 0 ? -24 : 24, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => {
            feedback("lock");
            onQuickFeedback?.(`${active ? `${active.display_name} picked` : "Picked"}: ${opt}`);
            act("pick_option", { option: i === 0 ? "A" : "B" }, round.active_player_id);
          }}
          className={cx("lip flex min-h-56 items-center justify-center rounded-[2rem] p-4 text-center text-2xl font-extrabold leading-tight disabled:opacity-60", i === 0 ? "paper" : "glass-on")}
        >
          {opt}
        </motion.button>
      ))}
      <span aria-hidden className="paper pointer-events-none absolute left-1/2 top-1/2 flex h-12 w-12 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full text-sm font-black shadow-lg">
        OR
      </span>
    </div>
  );
}

function RapidFire({ round, act, busy, selfId, isHost = true }: GameViewProps) {
  const s = round.public_state;
  const left = useCountdown(round, round.status === "COLLECTING");
  const answered = Number(s.items_answered || 0);
  if (round.status === "REVEAL") return <Stamp>{answered} answered!</Stamp>;
  const canControl = !selfId || isHost || selfId === round.active_player_id;
  return (
    <div className="space-y-4 text-center">
      <TimerRing total={Number(s.timer_seconds || 30)} left={left} />
      <p className="paper mx-auto w-fit rounded-full px-5 py-1 text-lg font-extrabold tabular-nums">
        Score: {answered}
      </p>
      {round.status === "PRESENTED" ? (
        canControl ? (
          <Button variant="paper" size="lg" className="w-full" disabled={busy} onClick={() => act("start_timer")}>
            <Play className="h-5 w-5 fill-current" aria-hidden /> Start Timer
          </Button>
        ) : (
          <p className="glass mx-auto w-fit rounded-full px-4 py-2 text-xs font-bold">Get ready to shout fast answers!</p>
        )
      ) : canControl ? (
        <>
          <div className="grid grid-cols-3 gap-3">
            <Button variant="paper" size="lg" className="col-span-2 !min-h-24 !text-2xl" disabled={busy || left === 0} onClick={() => act("answer_item")}>
              <Zap className="h-6 w-6 fill-current" aria-hidden /> Got it +1
            </Button>
            <Button variant="glass" size="lg" className="!min-h-24" disabled={busy || left === 0} onClick={() => act("pass_item")}>
              Pass
            </Button>
          </div>
          <Button variant={left === 0 ? "paper" : "glass"} className="w-full" disabled={busy} onClick={() => act("finish_burst")}>
            Finish Burst
          </Button>
        </>
      ) : (
        <p className="glass mx-auto w-fit rounded-full px-4 py-2 text-xs font-bold">Keep count! Cheer them on!</p>
      )}
    </div>
  );
}

function FiveSecondRule({ round, act, busy, selfId, isHost = true }: GameViewProps) {
  const s = round.public_state;
  const left = useCountdown(round, round.status === "COLLECTING");
  if (round.status === "REVEAL") return <Stamp>{s.outcome === "success" ? "Nailed it!" : "Too slow!"}</Stamp>;
  const canJudge = !selfId || isHost;
  return (
    <div className="space-y-4">
      <TimerRing total={Number(s.timer_seconds || 5)} left={left} />
      {round.status === "PRESENTED" && canJudge && (
        <Button variant="paper" size="lg" className="w-full" disabled={busy} onClick={() => act("start_timer")}>
          <Play className="h-5 w-5 fill-current" aria-hidden /> Start {Number(s.timer_seconds || 5)}s Timer
        </Button>
      )}
      {canJudge ? (
        <div className="grid grid-cols-2 gap-3">
          <Button
            variant={round.status === "COLLECTING" ? "paper" : "glass"}
            size="lg"
            className="!min-h-16"
            disabled={busy}
            onClick={() => {
              feedback("win");
              act("judge", { outcome: "success" });
            }}
          >
            <Check className="h-5 w-5" aria-hidden /> Nailed 3
          </Button>
          <Button variant="glass" size="lg" className="!min-h-16" disabled={busy} onClick={() => act("judge", { outcome: "failed" })}>
            <X className="h-5 w-5" aria-hidden /> Missed
          </Button>
        </div>
      ) : (
        <p className="glass mx-auto w-fit rounded-full px-4 py-2 text-center text-xs font-bold">
          {round.status === "PRESENTED" ? "Host starts the clock!" : "Shout 3 answers before time ends!"}
        </p>
      )}
    </div>
  );
}

function HotSeat({ round, act, busy, selfId, isHost = true }: GameViewProps) {
  const index = Number(round.public_state.seat_index || 0);
  const total = Number(round.public_state.seat_prompts_total || 3);
  const canControl = !selfId || isHost || selfId === round.active_player_id;
  return (
    <div className="space-y-4">
      <div className="flex flex-col items-center gap-1.5">
        <span className="text-xs font-extrabold uppercase tracking-wider opacity-85">
          Question {Math.min(index + 1, total)} of {total}
        </span>
        <div className="flex items-center justify-center gap-2" role="img" aria-label={`Question ${index + 1} of ${total}`}>
          {Array.from({ length: total }, (_, i) => (
            <span key={i} className={cx("h-3 rounded-full transition-all", i === index ? "paper w-12" : i < index ? "glass-on w-6" : "glass w-6")} />
          ))}
        </div>
      </div>
      {canControl ? (
        <>
          <Button variant="paper" size="lg" className="w-full" disabled={busy} onClick={() => act("answer_prompt")}>
            Answered +1
          </Button>
          <div className="grid grid-cols-2 gap-3">
            <Button variant="glass" disabled={busy} onClick={() => act("skip_prompt")}>
              Next question
            </Button>
            <Button variant="glass" disabled={busy} onClick={() => act("finish_seat")}>
              Leave the seat
            </Button>
          </div>
        </>
      ) : (
        <p className="glass mx-auto w-fit rounded-full px-4 py-2 text-xs font-bold">Listen &amp; react out loud!</p>
      )}
    </div>
  );
}

function WrongAnswersOnly({ round, players, act, busy, selfId, isHost = true }: GameViewProps) {
  const voters = useVoters(players, selfId);
  const [text, setText] = useState("");
  const subCount = Number(round.public_state.submission_count || 0);
  if (round.status === "REVEAL") {
    const answers = Object.entries((round.public_state.submissions as Record<string, string>) || {});
    const canPick = !selfId || isHost;
    return (
      <div className="space-y-3">
        <p className="text-center text-sm font-extrabold">
          {canPick ? "Tap the funniest wrong answer!" : "Vote out loud for the funniest one!"}
        </p>
        <div className="grid gap-3 sm:grid-cols-2">
          {answers.map(([id, answer], i) => (
            <motion.button
              key={id}
              type="button"
              disabled={busy || !canPick}
              initial={{ opacity: 0, y: 18, rotate: 0 }}
              animate={{ opacity: 1, y: 0, rotate: i % 2 ? 1.5 : -1.5 }}
              transition={{ delay: i * 0.08 }}
              onClick={() => {
                feedback("win");
                act("pick_winner", { winner_id: id });
              }}
              className={cx("paper rounded-2xl p-4 text-left", canPick && "lip")}
            >
              <span className="block text-lg font-extrabold leading-snug">{answer}</span>
              <span className="mt-1 inline-flex items-center gap-1.5 text-xs font-bold opacity-75">
                <Avatar name={playerName(players, id)} size={20} />
                {playerName(players, id)}
              </span>
            </motion.button>
          ))}
        </div>
      </div>
    );
  }
  return (
    <div className="space-y-4">
      <VoterStrip voters={voters} selfId={selfId} label="Now writing" serverVoteCount={subCount} />
      {!voters.finished && (
        <form
          className="flex gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            if (!text.trim()) return;
            act("submit_answer", { text }, voters.voterId);
            voters.record();
            setText("");
          }}
        >
          <input
            aria-label="Your wrong answer"
            value={text}
            maxLength={240}
            onChange={(e) => setText(e.target.value)}
            placeholder="Write a silly wrong answer…"
            className="min-h-14 min-w-0 flex-1 rounded-2xl px-4 text-lg font-semibold outline-none"
          />
          <Button variant="paper" size="lg" type="submit" disabled={busy || !text.trim()}>
            Lock
          </Button>
        </form>
      )}
      <RevealButton label="Reveal Answers" count={subCount} busy={busy} onClick={() => act("reveal")} isHost={isHost} selfId={selfId} />
    </div>
  );
}

function FinishTheSentence({ completion }: GameViewProps) {
  const [text, setText] = useState("");
  useEffect(() => {
    completion.current = text;
  }, [text, completion]);
  return (
    <div className="space-y-2">
      <textarea
        aria-label="Your ending"
        value={text}
        maxLength={240}
        rows={3}
        onChange={(e) => setText(e.target.value)}
        placeholder="Say it out loud, or write your ending here…"
        className="w-full resize-none rounded-3xl p-5 text-2xl font-bold outline-none"
      />
      <p className="text-center text-xs font-semibold opacity-80">Typing is optional — just say it out loud!</p>
    </div>
  );
}

function TwoTruths({ round, players, act, busy, selfId, isHost = true }: GameViewProps) {
  const voters = useVoters(players, selfId, round.active_player_id);
  const [statements, setStatements] = useState(["", "", ""]);
  const [lie, setLie] = useState<number | null>(null);
  const shown = (round.public_state.statements as string[]) || [];
  const stepIndex = round.status === "SELECTING" ? 0 : round.status === "REVEAL" ? 2 : 1;

  if (round.status === "SELECTING") {
    if (selfId && selfId !== round.active_player_id) {
      return (
        <div className="space-y-4 text-center">
          <StepPills steps={["Write", "Guess", "Reveal"]} current={stepIndex} />
          <div className="glass mx-auto flex w-full max-w-sm flex-col items-center gap-2 rounded-3xl p-6">
            <Clock className="h-8 w-8 opacity-85" aria-hidden />
            <p className="text-lg font-extrabold">{playerName(players, round.active_player_id)} is writing…</p>
            <p className="text-xs font-semibold opacity-80">Two truths and one sneaky lie.</p>
          </div>
        </div>
      );
    }
    return (
      <div className="space-y-3">
        <StepPills steps={["Write", "Guess", "Reveal"]} current={stepIndex} />
        <p className="text-center text-xs font-bold opacity-90">Write 3 lines, then tap the one that is the LIE.</p>
        {statements.map((value, i) => (
          <div key={i} className="flex gap-2">
            <input
              aria-label={`Claim ${i + 1}`}
              value={value}
              maxLength={200}
              onChange={(e) => setStatements(statements.map((s, j) => (j === i ? e.target.value : s)))}
              placeholder={`Claim ${i + 1}`}
              className="min-h-14 min-w-0 flex-1 rounded-2xl px-4 font-semibold outline-none"
            />
            <button
              type="button"
              aria-label={`Mark claim ${i + 1} as the lie`}
              aria-pressed={lie === i}
              onClick={() => {
                feedback("tap");
                setLie(i);
              }}
              className={cx("tap min-h-14 w-20 shrink-0 rounded-2xl text-sm font-black", lie === i ? "paper" : "glass")}
            >
              {lie === i ? "LIE!" : "True"}
            </button>
          </div>
        ))}
        <Button
          variant="paper"
          size="lg"
          className="w-full"
          disabled={busy || lie === null || statements.some((s) => !s.trim())}
          onClick={() => {
            feedback("lock");
            act("submit_statements", { statements, lie_index: lie }, round.active_player_id);
          }}
        >
          {lie === null ? "Tap which one is the LIE" : "Lock and hide the lie"}
        </Button>
      </div>
    );
  }

  const lieIndex = Number(round.public_state.lie_index ?? -1);
  const revealed = round.status === "REVEAL";
  const guessing = !revealed && !voters.finished && selfId !== round.active_player_id;
  const guessCount = Number(round.public_state.guess_count || 0);
  return (
    <div className="space-y-4">
      <StepPills steps={["Write", "Guess", "Reveal"]} current={stepIndex} />
      {guessing && <VoterStrip voters={voters} selfId={selfId} label="Tap the lie — guess from" serverVoteCount={guessCount} />}
      <div className="space-y-3">
        {shown.map((statement, i) => (
          <button
            key={i}
            type="button"
            disabled={busy || !guessing}
            onClick={() => {
              act("submit_guess", { guess_index: i }, voters.voterId);
              voters.record();
            }}
            className={cx(
              "flex w-full items-center gap-3 rounded-3xl p-4 text-left text-lg font-bold",
              revealed && i === lieIndex ? "paper" : "glass",
              guessing && "lip",
              revealed && i !== lieIndex && "opacity-70"
            )}
          >
            <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-current/15 text-sm font-black">
              {i + 1}
            </span>
            <span className="flex-1">{statement}</span>
            {revealed && i === lieIndex && <span className="rotate-[-6deg] text-xl font-black">LIE!</span>}
          </button>
        ))}
      </div>
      {!revealed && <RevealButton label="Reveal The Lie" count={guessCount} busy={busy} onClick={() => act("reveal")} isHost={isHost} selfId={selfId} />}
    </div>
  );
}

function FriendshipTest({ round, players, options, act, busy, selfId, isHost = true }: GameViewProps) {
  const voters = useVoters(players, selfId, round.active_player_id);
  const [value, setValue] = useState("");
  const subject = playerName(players, round.active_player_id);
  const state = round.public_state;
  const stepIndex = round.status === "SELECTING" ? 0 : round.status === "REVEAL" ? 2 : 1;

  const choose = (onPick: (answer: string) => void, submitLabel: string) =>
    options.length > 0 ? (
      <div className="grid gap-2.5 sm:grid-cols-2">
        {options.map((opt) => (
          <button key={opt} type="button" disabled={busy} onClick={() => onPick(opt)} className="lip paper min-h-14 rounded-2xl px-4 text-lg font-extrabold">
            {opt}
          </button>
        ))}
      </div>
    ) : (
      <form
        className="flex gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          if (!value.trim()) return;
          onPick(value);
          setValue("");
        }}
      >
        <input
          aria-label={submitLabel}
          value={value}
          maxLength={160}
          onChange={(e) => setValue(e.target.value)}
          placeholder="Type your answer…"
          className="min-h-14 min-w-0 flex-1 rounded-2xl px-4 text-lg font-semibold outline-none"
        />
        <Button variant="paper" size="lg" type="submit" disabled={busy || !value.trim()}>
          {submitLabel}
        </Button>
      </form>
    );

  if (round.status === "SELECTING") {
    if (selfId && selfId !== round.active_player_id) {
      return (
        <div className="space-y-4 text-center">
          <StepPills steps={["Secret", "Guess", "Compare"]} current={stepIndex} />
          <div className="glass mx-auto flex w-full max-w-sm flex-col items-center gap-2 rounded-3xl p-6">
            <Clock className="h-8 w-8 opacity-85" aria-hidden />
            <p className="text-lg font-extrabold">{subject} is choosing…</p>
            <p className="text-xs font-semibold opacity-80">Their answer stays hidden until reveal.</p>
          </div>
        </div>
      );
    }
    return (
      <div className="space-y-3">
        <StepPills steps={["Secret", "Guess", "Compare"]} current={stepIndex} />
        <p className="text-center font-bold">{subject}, lock in your real answer</p>
        {choose((answer) => {
          feedback("lock");
          act("submit_secret_answer", { answer }, round.active_player_id);
        }, "Lock it")}
      </div>
    );
  }

  if (round.status === "REVEAL") {
    const matched = (state.matched_player_ids as string[]) || [];
    return (
      <div className="space-y-4 text-center">
        <StepPills steps={["Secret", "Guess", "Compare"]} current={stepIndex} />
        <p className="text-sm font-bold">{subject}&apos;s real answer</p>
        <Stamp>{String(state.secret_answer || "")}</Stamp>
        {matched.length === 0 ? (
          <p className="font-bold">Nobody matched this time!</p>
        ) : (
          <div className="space-y-2">
            <p className="text-xs font-extrabold uppercase tracking-wider opacity-85">Guessed it right!</p>
            <div className="flex flex-wrap justify-center gap-4">
              {matched.map((id) => (
                <span key={id} className="flex flex-col items-center gap-1 font-extrabold">
                  <Heart className="h-6 w-6 fill-current" aria-hidden />
                  <Avatar name={playerName(players, id)} size={56} ringColor={playerColor(playerName(players, id))} />
                  {playerName(players, id)}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    );
  }

  const guessing = !voters.finished && selfId !== round.active_player_id;
  const guessCount = Number(state.guess_count || 0);
  return (
    <div className="space-y-4">
      <StepPills steps={["Secret", "Guess", "Compare"]} current={stepIndex} />
      {guessing ? (
        <>
          <VoterStrip voters={voters} selfId={selfId} label={`What did ${subject} say? Guess from`} serverVoteCount={guessCount} />
          {choose((guess) => {
            act("submit_guess", { guess }, voters.voterId);
            voters.record();
          }, "Guess")}
        </>
      ) : selfId === round.active_player_id ? (
        <p className="glass mx-auto w-fit rounded-full px-4 py-2 text-center text-xs font-bold">
          Your secret is locked! Everyone else is guessing ({guessCount} in).
        </p>
      ) : null}
      <RevealButton label="Reveal Answer" count={guessCount} busy={busy} onClick={() => act("reveal")} isHost={isHost} selfId={selfId} />
    </div>
  );
}

export const GAME_VIEWS: Record<string, (props: GameViewProps) => React.ReactNode> = {
  truth_or_dare: TruthOrDare,
  never_have_i_ever: NeverHaveIEver,
  most_likely_to: MostLikelyTo,
  would_you_rather: WouldYouRather,
  this_or_that: ThisOrThat,
  rapid_fire: RapidFire,
  five_second_rule: FiveSecondRule,
  hot_seat: HotSeat,
  wrong_answers_only: WrongAnswersOnly,
  finish_the_sentence: FinishTheSentence,
  two_truths_and_a_lie: TwoTruths,
  friendship_test: FriendshipTest,
};
