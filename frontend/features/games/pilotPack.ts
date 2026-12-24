import { MaturityMode, MoodMode } from "@/lib/types";

export interface MoodDefinition {
  id: string;
  label: string;
  tagline: string;
  adultOnly: boolean;
  accent: string;
}

export const MOOD_CATALOGUE: MoodDefinition[] = [
  { id: "funny", label: "Funny", tagline: "Comedy & playful embarrassment", adultOnly: false, accent: "amber" },
  { id: "reckless", label: "Reckless", tagline: "Socially bold & unexpected dares", adultOnly: false, accent: "rose" },
  { id: "savage", label: "Savage", tagline: "Witty roasts & awkward truths", adultOnly: false, accent: "orange" },
  { id: "romantic", label: "Romantic", tagline: "Chemistry & couple sparks", adultOnly: false, accent: "pink" },
  { id: "spicy", label: "Spicy (18+)", tagline: "Mature intimate & daring prompts", adultOnly: true, accent: "red" },
  { id: "awkward", label: "Awkward", tagline: "Cringey confessions & stories", adultOnly: false, accent: "yellow" },
  { id: "deep", label: "Deep", tagline: "Meaningful & heartfelt moments", adultOnly: false, accent: "indigo" },
  { id: "chaotic", label: "Chaotic", tagline: "Absurd wild-card energy", adultOnly: false, accent: "fuchsia" },
  { id: "competitive", label: "Competitive", tagline: "Rivalries & fast showdowns", adultOnly: false, accent: "cyan" },
  { id: "wholesome", label: "Wholesome", tagline: "Warm appreciation & kindness", adultOnly: false, accent: "emerald" },
  { id: "nostalgic", label: "Nostalgic", tagline: "Throwbacks & shared memories", adultOnly: false, accent: "violet" },
  { id: "icebreaker", label: "Icebreaker", tagline: "Easy & welcoming starters", adultOnly: false, accent: "teal" },
  { id: "mysterious", label: "Mysterious", tagline: "Secrets & unexpected twists", adultOnly: false, accent: "purple" },
];

export interface OfflinePromptItem {
  id: string;
  game_id: string;
  prompt_kind: string;
  maturity_bucket: MaturityMode;
  mood_tags?: string[];
  en: string;
  options_en?: string[];
}

export const OFFLINE_PILOT_PACK: OfflinePromptItem[] = [
  {
    id: "off_tod_t1",
    game_id: "truth_or_dare",
    prompt_kind: "truth",
    maturity_bucket: "normal",
    en: "What is the funniest harmless lie you believed as a kid?",
  },
  {
    id: "off_tod_d1",
    game_id: "truth_or_dare",
    prompt_kind: "dare",
    maturity_bucket: "normal",
    en: "Speak in a dramatic movie trailer voice until your next turn.",
  },
  {
    id: "off_nhie_1",
    game_id: "never_have_i_ever",
    prompt_kind: "statement",
    maturity_bucket: "normal",
    en: "Never have I ever waved back at someone who was waving at the person behind me.",
  },
  {
    id: "off_mlt_1",
    game_id: "most_likely_to",
    prompt_kind: "nomination",
    maturity_bucket: "normal",
    en: "Who is most likely to turn a 10-minute errand into a 3-hour adventure?",
  },
  {
    id: "off_wyr_1",
    game_id: "would_you_rather",
    prompt_kind: "dilemma",
    maturity_bucket: "normal",
    en: "Would you rather have free flights for life or free gourmet food for life?",
    options_en: ["Free flights for life", "Free gourmet food for life"],
  },
  {
    id: "off_tot_1",
    game_id: "this_or_that",
    prompt_kind: "binary",
    maturity_bucket: "normal",
    en: "Midnight road trip or cozy rainy movie night?",
    options_en: ["Midnight road trip", "Cozy movie night"],
  },
  {
    id: "off_rf_1",
    game_id: "rapid_fire",
    prompt_kind: "rapid",
    maturity_bucket: "normal",
    en: "Quick: favorite comfort dish when you're exhausted?",
  },
  {
    id: "off_5sr_1",
    game_id: "five_second_rule",
    prompt_kind: "five_second",
    maturity_bucket: "normal",
    en: "Name 3 things you always find inside a messy backpack!",
  },
  {
    id: "off_hs_1",
    game_id: "hot_seat",
    prompt_kind: "hot_seat",
    maturity_bucket: "normal",
    en: "What is one small routine that always puts you in a good mood?",
  },
  {
    id: "off_wao_1",
    game_id: "wrong_answers_only",
    prompt_kind: "wrong_answer",
    maturity_bucket: "normal",
    en: "What does the 'Airplane Mode' button on a phone actually do?",
  },
  {
    id: "off_fts_1",
    game_id: "finish_the_sentence",
    prompt_kind: "sentence",
    maturity_bucket: "normal",
    en: "If I could instantly teleport anywhere for dinner tonight, I would...",
  },
  {
    id: "off_2t1l_1",
    game_id: "two_truths_and_a_lie",
    prompt_kind: "theme",
    maturity_bucket: "normal",
    en: "Theme: Travel & Food — share two real stories and one believable bluff.",
  },
  {
    id: "off_ft_1",
    game_id: "friendship_test",
    prompt_kind: "preference",
    maturity_bucket: "normal",
    mood_tags: ["wholesome", "funny"],
    en: "What is the subject's go-to comfort drink?",
    options_en: ["Iced Coffee", "Masala Chai", "Hot Chocolate", "Fresh Lemonade"],
  },
  {
    id: "off_tod_reckless_1",
    game_id: "truth_or_dare",
    prompt_kind: "dare",
    maturity_bucket: "normal",
    mood_tags: ["reckless", "chaotic", "funny"],
    en: "Deliver an intense Bollywood-style love confession to the nearest chair or houseplant.",
  },
  {
    id: "off_tod_savage_1",
    game_id: "truth_or_dare",
    prompt_kind: "truth",
    maturity_bucket: "normal",
    mood_tags: ["savage", "awkward"],
    en: "Who in this room takes the longest to reply to a simple two-word text, and why?",
  },
];

export interface OfflinePickOptions {
  gameId: string;
  kind?: string;
  maturityMode?: MaturityMode;
  moodMode?: MoodMode;
  selectedMoods?: string[];
  seenIds?: Set<string>;
}

export function pickOfflinePrompt(
  gameIdOrOpts: string | OfflinePickOptions,
  kindArg?: string
): OfflinePromptItem {
  const opts: OfflinePickOptions =
    typeof gameIdOrOpts === "string"
      ? { gameId: gameIdOrOpts, kind: kindArg }
      : gameIdOrOpts;

  const allowedMaturity: MaturityMode[] =
    opts.maturityMode === "adult"
      ? ["normal", "teen", "adult"]
      : opts.maturityMode === "teen"
        ? ["normal", "teen"]
        : ["normal"];

  let candidates = OFFLINE_PILOT_PACK.filter(
    (p) =>
      p.game_id === opts.gameId &&
      allowedMaturity.includes(p.maturity_bucket) &&
      (!opts.kind || p.prompt_kind === opts.kind)
  );
  if (opts.seenIds?.size) {
    const unseen = candidates.filter((p) => !opts.seenIds?.has(p.id));
    if (unseen.length) candidates = unseen;
  }
  if (opts.moodMode && opts.moodMode !== "surprise" && opts.selectedMoods?.length) {
    candidates = candidates.filter((p) =>
      (p.mood_tags || ["funny"]).some((m) => opts.selectedMoods?.includes(m))
    );
  }
  // Nothing fits: say so. Another mood or an older age group is never substituted.
  if (!candidates.length) {
    return {
      id: `off_none_${opts.gameId}`,
      game_id: opts.gameId,
      prompt_kind: opts.kind || "notice",
      maturity_bucket: "normal",
      mood_tags: [],
      en: "No offline card fits this mood and age group. Change the mood or pick another game.",
    };
  }
  return candidates[Math.floor(Math.random() * candidates.length)];
}
