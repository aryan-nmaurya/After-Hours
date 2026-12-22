import { describe, expect, it } from "vitest";
import manifest from "@/app/manifest";
import { pickOfflinePrompt } from "@/features/games/pilotPack";
import { listOfflineGameDefinitions } from "@/features/games/registry";

describe("Offline pilot pack and PWA manifest", () => {
  it("provides English prompts only for all 12 core games", () => {
    const games = listOfflineGameDefinitions();
    expect(games).toHaveLength(12);
    for (const g of games) {
      const prompt = pickOfflinePrompt(g.slug);
      expect(prompt.game_id).toBe(g.slug);
      expect(prompt.en.length).toBeGreaterThan(5);
      expect(prompt).not.toHaveProperty("hi");
      expect(prompt).not.toHaveProperty("hinglish");
    }
  });

  it("exposes After Hours standalone PWA manifest tokens", () => {
    const m = manifest();
    expect(m.name).toContain("After Hours");
    expect(m.short_name).toBe("After Hours");
    expect(m.display).toBe("standalone");
    expect(m.background_color).toBe("#0D0D14");
  });
});
