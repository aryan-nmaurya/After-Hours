import { describe, expect, it } from "vitest";
import { computeTurnInfo } from "@/lib/turn";
import {
  ageBandFromAge,
  buildInviteUrl,
  computeLobbyMaxMaturity,
  parseInviteUrl,
  sanitizeForViewer,
  type LobbyPlayer,
} from "@/lib/lan";
import type { GameRoundPublic, GameSessionSnapshot, SessionPlayer } from "@/lib/types";

const makePlayer = (id: string, name: string): SessionPlayer => ({
  id,
  source_profile_id: null,
  display_name: name,
  age_snapshot: 22,
  age_band_snapshot: "adult",
  adult_confirmed: true,
  turn_count: 0,
  targeted_count: 0,
  score: 0,
  seat_order: 0,
  is_active: true,
});

const makeRound = (overrides: Partial<GameRoundPublic>): GameRoundPublic => ({
  id: "r1",
  round_number: 1,
  game_slug: "truth_or_dare",
  status: "SELECTING",
  active_player_id: "p1",
  target_player_id: null,
  rendered_payload: {},
  public_state: {},
  allowed_actions: ["choose_kind", "skip"],
  deadline_at: null,
  ...overrides,
});

describe("Local multiplayer invite & safety helpers", () => {
  it("round-trips QR invite URLs and parses IP:port fallback", () => {
    const url = buildInviteUrl({ ip: "192.168.43.1", port: 45877, code: "ABC234", key: "secret123" });
    expect(parseInviteUrl(url)).toEqual({ ip: "192.168.43.1", port: 45877, code: "ABC234", key: "secret123" });
    expect(parseInviteUrl("192.168.1.25:45877")).toEqual({ ip: "192.168.1.25", port: 45877, code: "", key: "" });
    expect(parseInviteUrl("not-a-valid-url")).toBeNull();
  });

  it("caps room maturity when a teen, child, or unverified player joins", () => {
    const p = (name: string, age: number | null, verified: boolean): LobbyPlayer => ({
      id: name,
      display_name: name,
      age,
      age_band: ageBandFromAge(age),
      adult_verified: verified,
      is_host: false,
      is_ready: true,
      connected: true,
    });
    expect(computeLobbyMaxMaturity([p("A", 22, true), p("B", 25, true)])).toBe("adult");
    expect(computeLobbyMaxMaturity([p("A", 22, true), p("B", 25, false)])).toBe("teen");
    expect(computeLobbyMaxMaturity([p("A", 22, true), p("B", 16, false)])).toBe("teen");
    expect(computeLobbyMaxMaturity([p("A", 22, true), p("B", 11, false)])).toBe("normal");
    expect(computeLobbyMaxMaturity([p("A", 22, true), p("B", null, false)])).toBe("normal");
  });

  it("strips unrevealed secrets and votes before reveal", async () => {
    const base: GameSessionSnapshot = {
      id: "s1",
      status: "ACTIVE",
      device_mode: "multi_device",
      maturity_mode: "normal",
      locale: "en",
      rotation_mode: "random",
      round_limit: 10,
      current_round_number: 1,
      current_game_slug: "friendship_test",
      state_revision: 1,
      configuration: {},
      players: [makePlayer("p1", "Alex"), makePlayer("p2", "Sam")],
      current_round: makeRound({
        game_slug: "friendship_test",
        status: "COLLECTING",
        public_state: { secret_answer: "Mango", guesses: { p2: "Apple" }, guess_count: 1 },
      }),
      results: null,
      started_at: null,
      completed_at: null,
    };
    const safe = await sanitizeForViewer(base, "p2", false);
    expect(safe.current_round?.public_state.secret_answer).toBeUndefined();
    expect(safe.current_round?.public_state.guesses).toBeUndefined();
    expect(safe.current_round?.public_state.guess_count).toBe(1);
  });
});

describe("Turn visibility logic", () => {
  const players = [makePlayer("p1", "Alex"), makePlayer("p2", "Sam")];

  it("distinguishes YOUR TURN from another player's turn", () => {
    const self = computeTurnInfo(makeRound({ active_player_id: "p1" }), players, "p1");
    expect(self.eyebrow).toBe("YOUR TURN");
    expect(self.isYourTurn).toBe(true);

    const other = computeTurnInfo(makeRound({ active_player_id: "p1" }), players, "p2");
    expect(other.eyebrow).toBe("ALEX'S TURN");
    expect(other.isYourTurn).toBe(false);
  });

  it("handles pair, group, voting, and couple-vs-couple turns", () => {
    const pair = computeTurnInfo(makeRound({ active_player_id: "p1", target_player_id: "p2" }), players);
    expect(pair.mode).toBe("pair");
    expect(pair.headline).toContain("Alex");
    expect(pair.headline).toContain("Sam");

    const vote = computeTurnInfo(makeRound({ game_slug: "most_likely_to", active_player_id: null, status: "COLLECTING" }), players);
    expect(vote.mode).toBe("voting");
    expect(vote.headline).toBe("Time to vote!");

    const group = computeTurnInfo(makeRound({ game_slug: "finish_the_sentence", active_player_id: null, status: "PRESENTED" }), players);
    expect(group.mode).toBe("group");
    expect(group.eyebrow).toBe("EVERYONE PLAYS");

    const cvc = computeTurnInfo(
      makeRound({
        rendered_payload: { cvc_meta: { couple_a_label: "A & B", couple_b_label: "C & D" } },
      }),
      players
    );
    expect(cvc.mode).toBe("couple_vs_couple");
    expect(cvc.headline).toBe("A & B vs C & D");
  });
});
