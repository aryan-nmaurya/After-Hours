import { describe, expect, it } from "vitest";
import { MOOD_CATALOGUE, pickOfflinePrompt } from "@/features/games/pilotPack";

describe("Mood Catalogue & Offline Unpredictability", () => {
  it("exposes all 13 required moods with spicy restricted to adult", () => {
    const ids = MOOD_CATALOGUE.map((m) => m.id);
    for (const expected of [
      "funny",
      "reckless",
      "savage",
      "romantic",
      "spicy",
      "awkward",
      "deep",
      "chaotic",
      "competitive",
      "wholesome",
      "nostalgic",
      "icebreaker",
      "mysterious",
    ]) {
      expect(ids).toContain(expected);
    }
    const spicy = MOOD_CATALOGUE.find((m) => m.id === "spicy");
    expect(spicy?.adultOnly).toBe(true);
  });

  it("picks prompts matching mix/surprise moods without repeating seen IDs", () => {
    const seen = new Set<string>();
    const p1 = pickOfflinePrompt({
      gameId: "truth_or_dare",
      maturityMode: "normal",
      moodMode: "mix",
      selectedMoods: ["funny", "reckless", "chaotic"],
      seenIds: seen,
    });
    expect(p1).not.toBeNull();
    if (p1) seen.add(p1.id);

    const p2 = pickOfflinePrompt({
      gameId: "truth_or_dare",
      maturityMode: "normal",
      moodMode: "surprise",
      selectedMoods: [],
      seenIds: seen,
    });
    expect(p2).not.toBeNull();
    if (p1 && p2) {
      expect(p2.id).not.toBe(p1.id);
    }
  });

  it("says so instead of swapping in another mood or age group", () => {
    const pick = pickOfflinePrompt({
      gameId: "truth_or_dare",
      maturityMode: "normal",
      moodMode: "single",
      selectedMoods: ["spicy"],
    });
    expect(pick.id).toBe("off_none_truth_or_dare");
    expect(pick.en).toContain("Change the mood");
  });
});
