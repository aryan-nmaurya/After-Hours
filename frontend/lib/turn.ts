import { shortNames } from "@/lib/names";
import type { GameRoundPublic, SessionPlayer } from "@/lib/types";

const TURN_ACCENTS = ["#ff6b95", "#ffc15e", "#4be0a0", "#6fc8ff", "#b794ff", "#ff9466", "#5ee7e0", "#f28bd8"];

function turnAccent(name: string): string {
  let hash = 0;
  for (const ch of name) hash = (hash * 31 + ch.charCodeAt(0)) >>> 0;
  return TURN_ACCENTS[hash % TURN_ACCENTS.length];
}

export interface TurnInfo {
  mode: "individual" | "pair" | "group" | "voting" | "couple_vs_couple";
  eyebrow: string;
  headline: string;
  instruction: string;
  isYourTurn: boolean;
  active?: SessionPlayer;
  target?: SessionPlayer;
  accent: string;
  splashTitle: string;
  splashSub: string;
}

const ROUND_INSTRUCTIONS: Record<string, (status: string, isSelf: boolean, activeName: string) => string> = {
  truth_or_dare: (status, isSelf, name) =>
    status === "SELECTING"
      ? isSelf
        ? "Pick Truth or Dare"
        : `${name} picks Truth or Dare`
      : isSelf
        ? "Answer or do it, then tap Next"
        : `${name}, answer or do it, then tap Next`,
  never_have_i_ever: (status) =>
    status === "REVEAL" ? "See how everyone answered" : "Tap Have, Never, or Pass in secret",
  most_likely_to: (status) =>
    status === "REVEAL" ? "See who got the most votes" : "Tap the person who fits best",
  would_you_rather: (status) =>
    status === "REVEAL" ? "See how the room split" : "Pick the one you would choose",
  this_or_that: (_, isSelf, name) =>
    isSelf ? "Pick fast! No thinking." : `${name} picks fast`,
  rapid_fire: (status, isSelf, name) =>
    status === "PRESENTED"
      ? "Tap Start when ready"
      : status === "REVEAL"
        ? "Nice speed!"
        : isSelf
          ? "Shout answers fast!"
          : `Tap Got it for ${name}`,
  five_second_rule: (status, isSelf, name) =>
    status === "PRESENTED"
      ? "Tap Start for the 5-second clock"
      : status === "REVEAL"
        ? "Round done!"
        : `Can ${name} name 3 before zero?`,
  hot_seat: (_, isSelf, name) =>
    isSelf ? "All eyes on you. Answer out loud!" : `Listen up — ask ${name} more!`,
  wrong_answers_only: (status) =>
    status === "REVEAL" ? "Pick the funniest wrong answer" : "Write a silly wrong answer",
  finish_the_sentence: (_, isSelf, name) =>
    isSelf ? "Finish it out loud or type below" : `Listen to ${name}'s ending`,
  two_truths_and_a_lie: (status, isSelf, name) =>
    status === "SELECTING"
      ? isSelf
        ? "Write 2 truths and 1 lie"
        : `${name} is writing 3 claims`
      : status === "REVEAL"
        ? "Did you catch the lie?"
        : "Tap the statement you think is the lie",
  friendship_test: (status, isSelf, name) =>
    status === "SELECTING"
      ? isSelf
        ? "Lock in your real answer"
        : `${name} is picking in secret`
      : status === "REVEAL"
        ? "See who knows them best"
        : `Guess what ${name} picked`,
};

const VOTING_GAMES = new Set(["never_have_i_ever", "most_likely_to", "would_you_rather", "wrong_answers_only"]);

export function computeTurnInfo(
  round: GameRoundPublic,
  players: SessionPlayer[],
  selfPlayerId?: string | null
): TurnInfo {
  const payload = round.rendered_payload || {};
  const cvc = payload.cvc_meta as { couple_a_label?: string; couple_b_label?: string } | null | undefined;
  const short = shortNames(players);
  const active = players.find((p) => p.id === round.active_player_id);
  const target = players.find((p) => p.id === round.target_player_id && p.id !== round.active_player_id);
  const activeShort = active ? (short[active.id] || active.display_name).replace(/\.$/, "") : "Everyone";
  const targetShort = target ? (short[target.id] || target.display_name).replace(/\.$/, "") : "";
  const isSelf = Boolean(selfPlayerId && active && selfPlayerId === active.id);
  const isTargetSelf = Boolean(selfPlayerId && target && selfPlayerId === target.id);
  const getInstr = ROUND_INSTRUCTIONS[round.game_slug];
  const instruction = getInstr ? getInstr(round.status, isSelf, activeShort) : "Play this round together";

  if (cvc?.couple_a_label && cvc?.couple_b_label) {
    return {
      mode: "couple_vs_couple",
      eyebrow: "COUPLE VS COUPLE",
      headline: `${cvc.couple_a_label} vs ${cvc.couple_b_label}`,
      instruction: "Both couples play — best one wins!",
      isYourTurn: false,
      accent: "#ffc15e",
      splashTitle: "Couple vs Couple!",
      splashSub: `${cvc.couple_a_label} vs ${cvc.couple_b_label}`,
    };
  }

  if (active && target) {
    const yourPair = isSelf || isTargetSelf;
    return {
      mode: "pair",
      eyebrow: yourPair ? "YOUR TURN (PAIR)" : "PAIR TURN",
      headline: `${activeShort} & ${targetShort}`,
      instruction,
      isYourTurn: yourPair,
      active,
      target,
      accent: turnAccent(active.display_name),
      splashTitle: `${activeShort} & ${targetShort}`,
      splashSub: "This one's for you two!",
    };
  }

  if (active) {
    return {
      mode: "individual",
      eyebrow: isSelf ? "YOUR TURN" : `${activeShort.toUpperCase()}'S TURN`,
      headline: isSelf ? "You're up!" : active.display_name,
      instruction,
      isYourTurn: isSelf,
      active,
      accent: turnAccent(active.display_name),
      splashTitle: isSelf ? "You're up!" : `${activeShort}, you're up!`,
      splashSub: selfPlayerId ? (isSelf ? instruction : `Watch ${activeShort}'s screen`) : `Pass the phone to ${activeShort}`,
    };
  }

  if (VOTING_GAMES.has(round.game_slug) && round.status !== "REVEAL") {
    return {
      mode: "voting",
      eyebrow: "EVERYONE VOTES",
      headline: "Time to vote!",
      instruction,
      isYourTurn: true,
      accent: "#4be0a0",
      splashTitle: "Time to vote!",
      splashSub: "Everyone gets a turn",
    };
  }

  return {
    mode: "group",
    eyebrow: "EVERYONE PLAYS",
    headline: "All together!",
    instruction,
    isYourTurn: true,
    accent: "#6fc8ff",
    splashTitle: "Everyone, get ready!",
    splashSub: instruction,
  };
}
