"use client";

import { motion } from "motion/react";
import { Check, Crown, Heart, X } from "lucide-react";
import { useEffect, useState } from "react";
import { Avatar, Button, cx } from "@/components/ui";
import { feedback } from "@/lib/feedback";
import { shortNames } from "@/lib/names";
import { TimerRing, VoterStrip, playerName, useCountdown, useVoters, type GameViewProps } from "./shared";

const reveals = (n: number) => `${n} ${n === 1 ? "vote" : "votes"}`;

function RevealButton({ label, count, busy, onClick }: { label: string; count: number; busy: boolean; onClick: () => void }) {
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
      initial={{ scale: 1.8, rotate: -14, opacity: 0 }}
      animate={{ scale: 1, rotate: -4, opacity: 1 }}
      transition={{ type: "spring", stiffness: 420, damping: 18 }}
      className="paper mx-auto w-fit rounded-2xl px-6 py-3 text-3xl font-extrabold [font-family:var(--font-display)]"
    >
      {children}
    </motion.p>
  );
}

function TruthOrDare({ round, act, busy }: GameViewProps) {
  if (round.status !== "SELECTING") return null;
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {(["truth", "dare"] as const).map((kind, i) => (
        <button
          key={kind}
          type="button"
          aria-label={kind === "truth" ? "Truth" : "Dare"}
          disabled={busy}
          onClick={() => {
            feedback("reveal");
            act("choose_kind", { kind }, round.active_player_id);
          }}
          className={cx("lip flex min-h-36 flex-col items-center justify-center rounded-[2rem] disabled:opacity-50", i === 0 ? "paper" : "glass-on")}
        >
          <span className="text-5xl font-extrabold uppercase [font-family:var(--font-display)]">{kind}</span>
          <span className="text-sm font-bold opacity-80">{kind === "truth" ? "Answer honestly" : "Do the thing"}</span>
        </button>
      ))}
    </div>
  );
}

function NeverHaveIEver({ round, players, act, busy, selfId }: GameViewProps) {
  const voters = useVoters(players, selfId);
  const s = round.public_state;
  if (round.status === "REVEAL") {
    const bars = [
      { label: "Have", n: Number(s.have_count || 0) },
      { label: "Never", n: Number(s.never_count || 0) },
      { label: "Pass", n: Number(s.pass_count || 0) },
    ];
    const max = Math.max(1, ...bars.map((b) => b.n));
    return (
      <div className="flex h-48 items-end justify-center gap-4">
        {bars.map((b) => (
          <div key={b.label} className="flex h-full w-24 flex-col items-center justify-end gap-1">
            <span className="text-4xl font-extrabold">{b.n}</span>
            <motion.div initial={{ height: 0 }} animate={{ height: `${(b.n / max) * 100}%` }} className="paper min-h-2 w-full rounded-t-2xl" />
            <span className="text-sm font-bold">{b.label}</span>
          </div>
        ))}
      </div>
    );
  }
  return (
    <div className="space-y-4">
      <VoterStrip voters={voters} selfId={selfId} label="Secret answer from" />
      {!voters.finished && (
        <div className="grid grid-cols-3 gap-3">
          {(["have", "never", "pass"] as const).map((choice) => (
            <button
              key={choice}
              type="button"
              disabled={busy}
              onClick={() => {
                act("submit_response", { choice }, voters.voterId);
                voters.record();
              }}
              className={cx("lip flex h-20 w-full flex-col items-center justify-center rounded-3xl text-xl font-extrabold capitalize", choice === "pass" ? "glass" : "paper")}
            >
              {choice}
            </button>
          ))}
        </div>
      )}
      <RevealButton label="Reveal Totals" count={Number(s.response_count || 0)} busy={busy} onClick={() => act("reveal")} />
    </div>
  );
}

function MostLikelyTo({ round, players, act, busy, selfId }: GameViewProps) {
  const voters = useVoters(players, selfId);
  if (round.status === "REVEAL") {
    const winners = (round.public_state.winner_ids as string[]) || [];
    const tally = (round.public_state.tally as Record<string, number>) || {};
    return (
      <div className="flex flex-wrap justify-center gap-6">
        {winners.length === 0 && <Stamp>No votes</Stamp>}
        {winners.map((id) => (
          <motion.div key={id} initial={{ scale: 0.4 }} animate={{ scale: 1 }} transition={{ type: "spring", stiffness: 300, damping: 14 }} className="flex flex-col items-center gap-1">
            <Crown className="h-9 w-9" aria-hidden />
            <Avatar name={playerName(players, id)} size={104} />
            <span className="text-2xl font-extrabold">{playerName(players, id)}</span>
            <span className="text-sm font-bold">{reveals(tally[id] || 0)}</span>
          </motion.div>
        ))}
      </div>
    );
  }
  return (
    <div className="space-y-4">
      <VoterStrip voters={voters} selfId={selfId} label="Secret vote from" />
      {!voters.finished && (
        <div className="grid grid-cols-3 gap-2 sm:grid-cols-4">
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
              className="lip glass flex min-w-0 flex-col items-center gap-1.5 rounded-3xl px-1 py-3 text-sm font-bold"
            >
              <Avatar name={p.display_name} size={48} />
              <span className="w-full break-words leading-tight">{shortNames(players)[p.id]}</span>
            </button>
          ))}
        </div>
      )}
      <RevealButton label="Reveal Votes" count={Number(round.public_state.vote_count || 0)} busy={busy} onClick={() => act("reveal")} />
    </div>
  );
}

function WouldYouRather({ round, players, options, act, busy, selfId }: GameViewProps) {
  const voters = useVoters(players, selfId);
  const revealed = round.status === "REVEAL";
  return (
    <div className="space-y-4">
      {!revealed && <VoterStrip voters={voters} selfId={selfId} label="Secret pick from" />}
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
              className={cx("relative flex min-h-20 w-full items-center gap-3 overflow-hidden rounded-3xl px-5 py-3 text-left text-xl font-extrabold", i === 0 ? "paper" : "glass-on", !revealed && "lip", !revealed && voters.finished && "opacity-60")}
            >
              {revealed && (
                <motion.span aria-hidden initial={{ width: 0 }} animate={{ width: `${pct}%` }} className="absolute inset-y-0 left-0 bg-current opacity-15" />
              )}
              <span className="relative flex-1">{opt}</span>
              {revealed && <span className="relative text-3xl tabular-nums">{pct}%</span>}
            </button>
          );
        })}
      </div>
      {!revealed && <RevealButton label="Reveal Split" count={Number(round.public_state.vote_count || 0)} busy={busy} onClick={() => act("reveal")} />}
    </div>
  );
}

function ThisOrThat({ round, options, act, busy }: GameViewProps) {
  return (
    <div className="relative grid grid-cols-2 gap-3">
      {options.slice(0, 2).map((opt, i) => (
        <motion.button
          key={i}
          type="button"
          disabled={busy}
          initial={{ x: i === 0 ? -30 : 30, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => {
            feedback("lock");
            act("pick_option", { option: i === 0 ? "A" : "B" }, round.active_player_id);
          }}
          className={cx("lip flex min-h-56 items-center justify-center rounded-[2rem] p-4 text-center text-2xl font-extrabold disabled:opacity-60", i === 0 ? "paper" : "glass-on")}
        >
          {opt}
        </motion.button>
      ))}
      <span aria-hidden className="paper pointer-events-none absolute left-1/2 top-1/2 flex h-12 w-12 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full text-sm font-extrabold shadow-lg">
        OR
      </span>
    </div>
  );
}

function RapidFire({ round, act, busy }: GameViewProps) {
  const s = round.public_state;
  const left = useCountdown(round, round.status === "COLLECTING");
  const answered = Number(s.items_answered || 0);
  if (round.status === "REVEAL") return <Stamp>{answered} answered!</Stamp>;
  return (
    <div className="space-y-4 text-center">
      <TimerRing total={Number(s.timer_seconds || 30)} left={left} />
      <p className="text-lg font-extrabold">Answered: {answered}</p>
      {round.status === "PRESENTED" ? (
        <Button variant="paper" size="lg" className="w-full" disabled={busy} onClick={() => act("start_timer")}>
          Start Timer
        </Button>
      ) : (
        <>
          <div className="grid grid-cols-3 gap-3">
            <Button variant="paper" size="lg" className="col-span-2 !min-h-24 !text-2xl" disabled={busy || left === 0} onClick={() => act("answer_item")}>
              Got it +1
            </Button>
            <Button variant="glass" size="lg" className="!min-h-24" disabled={busy || left === 0} onClick={() => act("pass_item")}>
              Pass
            </Button>
          </div>
          <Button variant={left === 0 ? "paper" : "glass"} className="w-full" disabled={busy} onClick={() => act("finish_burst")}>
            Finish Burst
          </Button>
        </>
      )}
    </div>
  );
}

function FiveSecondRule({ round, act, busy }: GameViewProps) {
  const s = round.public_state;
  const left = useCountdown(round, round.status === "COLLECTING");
  if (round.status === "REVEAL") return <Stamp>{s.outcome === "success" ? "Nailed it!" : "Too slow"}</Stamp>;
  return (
    <div className="space-y-4">
      <TimerRing total={Number(s.timer_seconds || 5)} left={left} />
      {round.status === "PRESENTED" && (
        <Button variant="paper" size="lg" className="w-full" disabled={busy} onClick={() => act("start_timer")}>
          Start {Number(s.timer_seconds || 5)}s Timer
        </Button>
      )}
      <div className="grid grid-cols-2 gap-3">
        <Button variant={round.status === "COLLECTING" ? "paper" : "glass"} size="lg" disabled={busy} onClick={() => { feedback("win"); act("judge", { outcome: "success" }); }}>
          <Check className="h-5 w-5" aria-hidden /> Nailed 3
        </Button>
        <Button variant="glass" size="lg" disabled={busy} onClick={() => act("judge", { outcome: "failed" })}>
          <X className="h-5 w-5" aria-hidden /> Missed
        </Button>
      </div>
    </div>
  );
}

function HotSeat({ round, act, busy }: GameViewProps) {
  const index = Number(round.public_state.seat_index || 0);
  const total = Number(round.public_state.seat_prompts_total || 3);
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-center gap-2" aria-label={`Question ${index + 1} of ${total}`} role="img">
        {Array.from({ length: total }, (_, i) => (
          <span key={i} className={cx("h-3 rounded-full transition-all", i === index ? "paper w-10" : i < index ? "glass-on w-6" : "glass w-6")} />
        ))}
      </div>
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
    </div>
  );
}

function WrongAnswersOnly({ round, players, act, busy, selfId }: GameViewProps) {
  const voters = useVoters(players, selfId);
  const [text, setText] = useState("");
  if (round.status === "REVEAL") {
    const answers = Object.entries((round.public_state.submissions as Record<string, string>) || {});
    return (
      <div className="space-y-3">
        <p className="text-center text-sm font-bold">Tap the best wrong answer</p>
        <div className="grid gap-3 sm:grid-cols-2">
          {answers.map(([id, answer], i) => (
            <motion.button
              key={id}
              type="button"
              disabled={busy}
              initial={{ opacity: 0, y: 20, rotate: 0 }}
              animate={{ opacity: 1, y: 0, rotate: i % 2 ? 1.5 : -1.5 }}
              transition={{ delay: i * 0.08 }}
              onClick={() => { feedback("win"); act("pick_winner", { winner_id: id }); }}
              className="lip paper rounded-2xl p-4 text-left"
            >
              <span className="block text-lg font-extrabold">{answer}</span>
              <span className="text-xs font-bold opacity-70">{playerName(players, id)}</span>
            </motion.button>
          ))}
        </div>
      </div>
    );
  }
  return (
    <div className="space-y-4">
      <VoterStrip voters={voters} selfId={selfId} label="Now writing" />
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
          <input aria-label="Your wrong answer" value={text} maxLength={240} onChange={(e) => setText(e.target.value)} placeholder="A terrible answer…" className="min-h-14 min-w-0 flex-1 rounded-2xl px-4 text-lg font-semibold outline-none" />
          <Button variant="paper" size="lg" type="submit" disabled={busy || !text.trim()}>
            Lock
          </Button>
        </form>
      )}
      <RevealButton label="Reveal Answers" count={Number(round.public_state.submission_count || 0)} busy={busy} onClick={() => act("reveal")} />
    </div>
  );
}

function FinishTheSentence({ completion }: GameViewProps) {
  const [text, setText] = useState("");
  useEffect(() => {
    completion.current = text;
  }, [text, completion]);
  return (
    <textarea
      aria-label="Your ending"
      value={text}
      maxLength={240}
      rows={3}
      onChange={(e) => setText(e.target.value)}
      placeholder="…say it out loud, or write it here"
      className="w-full resize-none rounded-3xl p-5 text-2xl font-bold outline-none"
    />
  );
}

function TwoTruths({ round, players, act, busy, selfId }: GameViewProps) {
  const voters = useVoters(players, selfId, round.active_player_id);
  const [statements, setStatements] = useState(["", "", ""]);
  const [lie, setLie] = useState<number | null>(null);
  const shown = (round.public_state.statements as string[]) || [];

  if (round.status === "SELECTING") {
    if (selfId && selfId !== round.active_player_id) {
      return <p className="text-center text-lg font-bold">{playerName(players, round.active_player_id)} is writing…</p>;
    }
    return (
      <div className="space-y-3">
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
              onClick={() => { feedback("tap"); setLie(i); }}
              className={cx("tap min-h-14 w-20 shrink-0 rounded-2xl text-sm font-extrabold", lie === i ? "paper" : "glass")}
            >
              {lie === i ? "LIE" : "True"}
            </button>
          </div>
        ))}
        <Button
          variant="paper"
          size="lg"
          className="w-full"
          disabled={busy || lie === null || statements.some((s) => !s.trim())}
          onClick={() => { feedback("lock"); act("submit_statements", { statements, lie_index: lie }, round.active_player_id); }}
        >
          {lie === null ? "Mark which one is the lie" : "Lock and hide the lie"}
        </Button>
      </div>
    );
  }

  const lieIndex = Number(round.public_state.lie_index ?? -1);
  const revealed = round.status === "REVEAL";
  const guessing = !revealed && !voters.finished && selfId !== round.active_player_id;
  return (
    <div className="space-y-4">
      {guessing && <VoterStrip voters={voters} selfId={selfId} label="Which is the lie? Guess from" />}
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
            className={cx("flex w-full items-center gap-3 rounded-3xl p-4 text-left text-lg font-bold", revealed && i === lieIndex ? "paper" : "glass", guessing && "lip", revealed && i !== lieIndex && "opacity-70")}
          >
            <span className="flex-1">{statement}</span>
            {revealed && i === lieIndex && <span className="rotate-[-8deg] text-2xl font-extrabold">LIE!</span>}
          </button>
        ))}
      </div>
      {!revealed && <RevealButton label="Reveal The Lie" count={Number(round.public_state.guess_count || 0)} busy={busy} onClick={() => act("reveal")} />}
    </div>
  );
}

function FriendshipTest({ round, players, options, act, busy, selfId }: GameViewProps) {
  const voters = useVoters(players, selfId, round.active_player_id);
  const [value, setValue] = useState("");
  const subject = playerName(players, round.active_player_id);
  const state = round.public_state;

  const choose = (onPick: (answer: string) => void, submitLabel: string) =>
    options.length > 0 ? (
      <div className="grid gap-2 sm:grid-cols-2">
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
        <input aria-label={submitLabel} value={value} maxLength={160} onChange={(e) => setValue(e.target.value)} placeholder="Type it…" className="min-h-14 min-w-0 flex-1 rounded-2xl px-4 text-lg font-semibold outline-none" />
        <Button variant="paper" size="lg" type="submit" disabled={busy || !value.trim()}>
          {submitLabel}
        </Button>
      </form>
    );

  if (round.status === "SELECTING") {
    if (selfId && selfId !== round.active_player_id) return <p className="text-center text-lg font-bold">{subject} is choosing…</p>;
    return (
      <div className="space-y-3">
        <p className="text-center font-bold">{subject}, lock in your real answer</p>
        {choose((answer) => { feedback("lock"); act("submit_secret_answer", { answer }, round.active_player_id); }, "Lock it")}
      </div>
    );
  }

  if (round.status === "REVEAL") {
    const matched = (state.matched_player_ids as string[]) || [];
    return (
      <div className="space-y-4 text-center">
        <p className="text-sm font-bold">{subject}&apos;s answer</p>
        <Stamp>{String(state.secret_answer || "")}</Stamp>
        {matched.length === 0 ? (
          <p className="font-bold">Nobody matched</p>
        ) : (
          <div className="flex flex-wrap justify-center gap-4">
            {matched.map((id) => (
              <span key={id} className="flex flex-col items-center gap-1 font-bold">
                <Heart className="h-6 w-6 fill-current" aria-hidden />
                <Avatar name={playerName(players, id)} size={56} />
                {playerName(players, id)}
              </span>
            ))}
          </div>
        )}
      </div>
    );
  }

  const guessing = !voters.finished && selfId !== round.active_player_id;
  return (
    <div className="space-y-4">
      {guessing && (
        <>
          <VoterStrip voters={voters} selfId={selfId} label={`What did ${subject} say? Guess from`} />
          {choose((guess) => { act("submit_guess", { guess }, voters.voterId); voters.record(); }, "Guess")}
        </>
      )}
      <RevealButton label="Reveal Answer" count={Number(state.guess_count || 0)} busy={busy} onClick={() => act("reveal")} />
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
