import type { CSSProperties } from "react";
import {
  Flame,
  Hand,
  HeartHandshake,
  Laugh,
  PenLine,
  Scale,
  Split,
  Sofa,
  Timer,
  VenetianMask,
  Zap,
  Crown,
  type LucideIcon,
} from "lucide-react";

export interface GameTheme {
  name: string;
  hook: string;
  icon: LucideIcon;
  g1: string;
  g2: string;
  /** Text colour that reads on the g1→g2 field. */
  on: string;
}

const LIGHT = "#ffffff";

export const GAME_THEMES: Record<string, GameTheme> = {
  truth_or_dare: { name: "Truth or Dare", hook: "Spill it or do it", icon: Flame, g1: "#b4136d", g2: "#4f1c99", on: LIGHT },
  never_have_i_ever: { name: "Never Have I Ever", hook: "Confess by numbers", icon: Hand, g1: "#04705f", g2: "#0a4470", on: LIGHT },
  most_likely_to: { name: "Most Likely To", hook: "Point the finger", icon: Crown, g1: "#ffcf5c", g2: "#ff8f45", on: "#2b1400" },
  would_you_rather: { name: "Would You Rather", hook: "Split the room", icon: Scale, g1: "#3f2fc4", g2: "#7a1c86", on: LIGHT },
  this_or_that: { name: "This or That", hook: "No thinking, just pick", icon: Split, g1: "#6ff0e6", g2: "#86bcff", on: "#04202e" },
  rapid_fire: { name: "Rapid Fire", hook: "Beat the clock", icon: Zap, g1: "#c91c3a", g2: "#8f3502", on: LIGHT },
  five_second_rule: { name: "5 Second Rule", hook: "Three answers. Go.", icon: Timer, g1: "#ffe766", g2: "#ffae33", on: "#2a1b00" },
  hot_seat: { name: "Hot Seat", hook: "All eyes on you", icon: Sofa, g1: "#bd1b2c", g2: "#6d0d47", on: LIGHT },
  wrong_answers_only: { name: "Wrong Answers Only", hook: "Be gloriously wrong", icon: Laugh, g1: "#cdf563", g2: "#55dd8f", on: "#0f2405" },
  finish_the_sentence: { name: "Finish the Sentence", hook: "Complete the thought", icon: PenLine, g1: "#6822cf", g2: "#322582", on: LIGHT },
  two_truths_and_a_lie: { name: "Two Truths and a Lie", hook: "Catch the bluff", icon: VenetianMask, g1: "#961aa2", g2: "#45198a", on: LIGHT },
  friendship_test: { name: "Friendship Test", hook: "How well do you know them?", icon: HeartHandshake, g1: "#ff9ab8", g2: "#ffb98f", on: "#330818" },
};

export function gameTheme(slug: string): GameTheme {
  return GAME_THEMES[slug] ?? GAME_THEMES.truth_or_dare;
}

/** CSS variables consumed by .field, .paper and .glass. */
export function fieldStyle(slug: string): CSSProperties {
  const t = gameTheme(slug);
  return {
    "--g1": t.g1,
    "--g2": t.g2,
    "--on": t.on,
    "--paper-ink": t.on === LIGHT ? t.g2 : "#ffffff",
  } as CSSProperties;
}
