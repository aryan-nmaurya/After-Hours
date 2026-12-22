import { BaseOfflineGameEngine } from "@/features/games/engines/base";
import {
  FinishTheSentenceOfflineEngine,
  FiveSecondRuleOfflineEngine,
  FriendshipTestOfflineEngine,
  HotSeatOfflineEngine,
  MostLikelyToOfflineEngine,
  NeverHaveIEverOfflineEngine,
  RapidFireOfflineEngine,
  ThisOrThatOfflineEngine,
  TruthOrDareOfflineEngine,
  TwoTruthsAndALieOfflineEngine,
  WouldYouRatherOfflineEngine,
  WrongAnswersOnlyOfflineEngine,
} from "@/features/games/engines/coreGames";

const OFFLINE_ENGINES: Record<string, BaseOfflineGameEngine> = Object.fromEntries(
  [
    new TruthOrDareOfflineEngine(),
    new NeverHaveIEverOfflineEngine(),
    new MostLikelyToOfflineEngine(),
    new WouldYouRatherOfflineEngine(),
    new ThisOrThatOfflineEngine(),
    new RapidFireOfflineEngine(),
    new FiveSecondRuleOfflineEngine(),
    new HotSeatOfflineEngine(),
    new WrongAnswersOnlyOfflineEngine(),
    new FinishTheSentenceOfflineEngine(),
    new TwoTruthsAndALieOfflineEngine(),
    new FriendshipTestOfflineEngine(),
  ].map((e) => [e.slug, e])
);

export function getOfflineEngine(slug: string): BaseOfflineGameEngine {
  const engine = OFFLINE_ENGINES[slug];
  if (!engine) throw new Error(`Unknown offline game slug: ${slug}`);
  return engine;
}

export function listOfflineGameDefinitions() {
  return Object.values(OFFLINE_ENGINES).map((e) => ({
    slug: e.slug,
    name: e.name,
    tagline: e.tagline,
    description: e.description,
    min_players: e.minPlayers,
    max_players: e.maxPlayers,
    supports_offline: e.supportsOffline,
    supports_pass_and_play: e.supportsPassAndPlay,
    supports_multi_device: e.supportsMultiDevice,
    supports_adult: e.supportsAdult,
    is_group_round: e.isGroupRound,
    accent_color: e.accentColor,
  }));
}
