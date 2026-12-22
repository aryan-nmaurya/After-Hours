import {
  Flame,
  Hand,
  HeartHandshake,
  HelpCircle,
  MessageSquareQuote,
  Split,
  Sparkles,
  Timer,
  Users,
  Zap,
  Drama,
  Scale,
} from "lucide-react";

const GAME_ART: Record<
  string,
  { gradient: string; accent: string; badge: string; icon: typeof Flame }
> = {
  truth_or_dare: {
    gradient: "from-violet-600/35 via-fuchsia-600/20 to-pink-500/30",
    accent: "text-pink-300 border-pink-500/40",
    badge: "Classic Spotlight",
    icon: Flame,
  },
  never_have_i_ever: {
    gradient: "from-teal-500/30 via-emerald-500/15 to-cyan-500/25",
    accent: "text-teal-300 border-teal-500/40",
    badge: "Group Reveal",
    icon: Hand,
  },
  most_likely_to: {
    gradient: "from-amber-500/30 via-orange-500/15 to-rose-500/25",
    accent: "text-amber-300 border-amber-500/40",
    badge: "3+ Group Vote",
    icon: Users,
  },
  would_you_rather: {
    gradient: "from-indigo-500/30 via-violet-500/20 to-purple-500/25",
    accent: "text-indigo-300 border-indigo-500/40",
    badge: "Split Dilemma",
    icon: Scale,
  },
  this_or_that: {
    gradient: "from-cyan-500/30 via-sky-500/15 to-blue-500/25",
    accent: "text-cyan-300 border-cyan-500/40",
    badge: "Instant Pick",
    icon: Split,
  },
  rapid_fire: {
    gradient: "from-rose-500/35 via-amber-500/20 to-orange-500/25",
    accent: "text-rose-300 border-rose-500/40",
    badge: "Timed Burst",
    icon: Zap,
  },
  five_second_rule: {
    gradient: "from-amber-400/30 via-yellow-500/15 to-orange-500/25",
    accent: "text-amber-200 border-amber-400/40",
    badge: "5s Countdown",
    icon: Timer,
  },
  hot_seat: {
    gradient: "from-pink-600/35 via-rose-500/20 to-red-500/25",
    accent: "text-pink-200 border-pink-500/40",
    badge: "3-Question Streak",
    icon: Sparkles,
  },
  wrong_answers_only: {
    gradient: "from-lime-500/25 via-teal-500/15 to-emerald-500/25",
    accent: "text-lime-300 border-lime-500/40",
    badge: "Chaos Comedy",
    icon: HelpCircle,
  },
  finish_the_sentence: {
    gradient: "from-purple-500/30 via-violet-500/15 to-fuchsia-500/25",
    accent: "text-purple-300 border-purple-500/40",
    badge: "Story Starter",
    icon: MessageSquareQuote,
  },
  two_truths_and_a_lie: {
    gradient: "from-fuchsia-500/30 via-pink-500/20 to-violet-500/25",
    accent: "text-fuchsia-300 border-fuchsia-500/40",
    badge: "Private Bluff",
    icon: Drama,
  },
  friendship_test: {
    gradient: "from-teal-500/35 via-violet-500/20 to-pink-500/20",
    accent: "text-teal-200 border-teal-400/40",
    badge: "Know Each Other",
    icon: HeartHandshake,
  },
};

export function GameEmblem({ slug, size = "md" }: { slug: string; size?: "sm" | "md" | "lg" }) {
  const art = GAME_ART[slug] || GAME_ART.truth_or_dare;
  const Icon = art.icon;
  const dims =
    size === "sm" ? "h-9 w-9 rounded-xl" : size === "lg" ? "h-14 w-14 rounded-2xl" : "h-11 w-11 rounded-2xl";
  const iconDims = size === "sm" ? "h-4 w-4" : size === "lg" ? "h-7 w-7" : "h-5 w-5";

  return (
    <div
      className={`${dims} bg-gradient-to-br ${art.gradient} border ${art.accent} flex items-center justify-center shrink-0`}
    >
      <Icon className={iconDims} />
    </div>
  );
}

export function getGameArt(slug: string) {
  return GAME_ART[slug] || GAME_ART.truth_or_dare;
}
