import fs from "fs";
import path from "path";
import { describe, expect, it } from "vitest";
import { getOfflineEngine, listOfflineGameDefinitions } from "@/features/games/registry";

const vectorsPath = path.resolve(__dirname, "../../../docs/games/parity_vectors.json");

describe("Offline TypeScript game engines parity", () => {
  it("registers all 12 core games", () => {
    expect(listOfflineGameDefinitions()).toHaveLength(12);
  });

  it("matches every canonical parity vector", () => {
    const raw = fs.readFileSync(vectorsPath, "utf-8");
    const { vectors } = JSON.parse(raw);

    for (const vec of vectors) {
      const engine = getOfflineEngine(vec.game_slug);
      const ctx = {
        players: vec.players,
        maturityMode: "normal" as const,
        deviceMode: "pass_the_phone" as const,
        configuration: {},
      };
      const elig = engine.validate(ctx);
      if (vec.expected_eligible === false) {
        expect(elig.eligible, vec.name).toBe(false);
        continue;
      }

      expect(elig.eligible, vec.name).toBe(true);
      const engineState = engine.initialize(ctx);
      let roundState = engine.createRound(engineState, {
        activePlayerId: vec.active_player_id ?? null,
        targetPlayerId: null,
        promptPayload: { prompt_text: "Test prompt" },
      });

      const hiddenKeys: string[] = vec.assert_hidden_before_reveal || [];
      for (const act of vec.actions) {
        if (act.type === "reveal" && hiddenKeys.length > 0) {
          for (const k of hiddenKeys) {
            expect(roundState.public_state).not.toHaveProperty(k);
          }
        }
        const res = engine.applyAction(roundState, {
          action_type: act.type,
          actor_id: act.actor_id ?? null,
          payload: act.payload || {},
        });
        roundState = res.round_state;
      }

      expect(roundState.status, vec.name).toBe(vec.expected_final_status);
      expect(roundState.score_deltas, vec.name).toEqual(vec.expected_score_deltas);
      for (const k of vec.expected_public_keys || []) {
        expect(roundState.public_state, `${vec.name} missing ${k}`).toHaveProperty(k);
      }
      if ("expected_can_switch" in vec) {
        expect(engine.canSwitch(engineState, roundState)).toBe(vec.expected_can_switch);
      }
    }
  });
});
