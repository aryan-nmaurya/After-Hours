import { expect, test } from "@playwright/test";

const VIEWPORTS = [
  { width: 320, height: 568 },
  { width: 375, height: 812 },
  { width: 390, height: 844 },
  { width: 768, height: 1024 },
  { width: 1024, height: 768 },
  { width: 1440, height: 900 },
  { width: 1920, height: 1080 },
];

test.describe("Responsive layout across 320px to 1920px", () => {
  for (const vp of VIEWPORTS) {
    test(`home and games have zero horizontal overflow at ${vp.width}x${vp.height}`, async ({
      page,
    }, testInfo) => {
      await page.setViewportSize(vp);
      await page.goto("/home");
      await expect(page.getByRole("heading", { name: /After Hours/i })).toBeVisible();

      const overflowHome = await page.evaluate(
        () => document.documentElement.scrollWidth > window.innerWidth
      );
      expect(overflowHome).toBe(false);

      await page.goto("/games");
      await expect(page.getByRole("heading", { name: /Game Library/i })).toBeVisible();
      const overflowGames = await page.evaluate(
        () => document.documentElement.scrollWidth > window.innerWidth
      );
      expect(overflowGames).toBe(false);

      if (vp.width === 390) {
        await page.goto("/home");
        await page.screenshot({
          path: testInfo.outputPath("home-mobile-390.png"),
          fullPage: false,
        });
      }
      if (vp.width === 1440) {
        await page.goto("/home");
        await page.screenshot({
          path: testInfo.outputPath("home-desktop-1440.png"),
          fullPage: false,
        });
      }
    });
  }
});

test("end-to-end online setup, gameplay, pause/resume, and finish flow", async ({ page }, testInfo) => {
  await page.setViewportSize({ width: 1280, height: 800 });

  // 1. Create two players
  await page.goto("/players");
  await page.getByPlaceholder("e.g. Aarav").fill("Aarav");
  await page.getByPlaceholder("e.g. 22").fill("24");
  await page.getByRole("button", { name: /Save Player/i }).click();
  await expect(page.getByTestId("player-card-name").filter({ hasText: "Aarav" })).toBeVisible();

  await page.getByPlaceholder("e.g. Aarav").fill("Mira");
  await page.getByPlaceholder("e.g. 22").fill("23");
  await page.getByRole("button", { name: /Save Player/i }).click();
  await expect(page.getByTestId("player-card-name").filter({ hasText: "Mira" })).toBeVisible();

  // 2. Setup Wizard -> Select both players & launch
  await page.goto("/setup");
  await page.getByRole("button", { name: /Aarav/i }).click();
  await page.getByRole("button", { name: /Mira/i }).click();
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Relationships
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Safety & Vibe
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Choose Games
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Rotation & Mode
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Review & Launch
  await page.getByRole("button", { name: /Start Session/i }).click();

  // 3. Active Gameplay Stage
  await page.waitForURL(/\/play\/.+/);
  await expect(page.getByText(/Round 1/i)).toBeVisible();

  // Choose Truth in Truth or Dare
  const truthBtn = page.getByRole("button", { name: /^TRUTH$/i });
  if (await truthBtn.isVisible()) {
    await truthBtn.click();
  }
  await page.waitForTimeout(400);
  await page.screenshot({
    path: testInfo.outputPath("play-desktop.png"),
    fullPage: false,
  });

  // Skip round without penalty
  await page.getByRole("button", { name: /Skip/i }).click();
  await expect(page.getByText(/Round 2/i)).toBeVisible();

  // Pause and resume
  await page.getByRole("button", { name: /Pause session/i }).click();
  await expect(page.getByRole("heading", { name: /Session Paused/i })).toBeVisible();
  await page.getByRole("button", { name: /Resume/i }).click();
  await expect(page.getByText(/Round 2/i)).toBeVisible();

  // End session & verify leaderboard
  await page.getByRole("button", { name: /End session/i }).click();
  await expect(page.getByRole("heading", { name: /Session Complete/i })).toBeVisible();
});

test("offline classic mode runs locally without server", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/offline");
  await page.getByRole("button", { name: /Start Offline Game/i }).click();
  await expect(page.getByText(/Offline Classic/i)).toBeVisible();
  await page.getByRole("button", { name: /^TRUTH$/i }).click();
  await page.getByRole("button", { name: /Next Round/i }).click();
  await expect(page.getByText(/Round 2/i)).toBeVisible();
});

test("setup mood mixing and mid-session vibe adjustment work seamlessly", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 800 });

  await page.goto("/players");
  await page.getByPlaceholder("e.g. Aarav").fill("Kabir");
  await page.getByPlaceholder("e.g. 22").fill("24");
  await page.getByRole("button", { name: /Save Player/i }).click();
  await expect(page.getByTestId("player-card-name").filter({ hasText: "Kabir" })).toBeVisible();

  await page.getByPlaceholder("e.g. Aarav").fill("Riya");
  await page.getByPlaceholder("e.g. 22").fill("23");
  await page.getByRole("button", { name: /Save Player/i }).click();
  await expect(page.getByTestId("player-card-name").filter({ hasText: "Riya" })).toBeVisible();

  await page.goto("/setup");
  await page.getByRole("button", { name: /Kabir/i }).click();
  await page.getByRole("button", { name: /Riya/i }).click();
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Pair Relationships
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Safety & Vibe

  // Select Mix Moods + Reckless card (Spicy disabled since normal mode)
  await expect(page.getByRole("button", { name: /Spicy \(18\+\)/i })).toBeDisabled();
  await page.getByRole("button", { name: /Mix Moods/i }).click();
  await page.getByRole("button", { name: /Reckless/i }).click();
  await expect(page.getByRole("button", { name: /^Next$/i })).toBeEnabled();

  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Choose Games
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Rotation & Mode
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Review & Launch
  await page.getByRole("button", { name: /Start Session/i }).click();

  await page.waitForURL(/\/play\/.+/);
  await expect(page.getByText(/Round 1/i)).toBeVisible();

  // Mid-session Vibe drawer opens and switches to Surprise without losing round progress
  await page.getByRole("button", { name: /Adjust session moods/i }).click();
  await page.getByRole("button", { name: /^surprise$/i }).click();
  await page.getByRole("button", { name: /Apply Vibes/i }).click();
  await page.getByRole("button", { name: /Skip/i }).click();
  await expect(page.getByText(/Round 2/i)).toBeVisible();
});

test("setup prunes ineligible preselected game and strips spicy when safety cap drops", async ({
  page,
}) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/setup?game=most_likely_to");

  // Quick-create two verified adult players
  await page.getByPlaceholder("Name", { exact: true }).fill("Dev");
  await page.getByPlaceholder("Age (optional)").fill("24");
  await page.getByLabel(/Confirm 18\+ Adult Mode opt-in/i).check();
  await page.getByRole("button", { name: /Add Player/i }).click();
  await expect(page.getByRole("button", { name: /Dev \(adult\)/i })).toBeVisible();

  await page.getByPlaceholder("Name", { exact: true }).fill("Tara");
  await page.getByPlaceholder("Age (optional)").fill("23");
  await page.getByLabel(/Confirm 18\+ Adult Mode opt-in/i).check();
  await page.getByRole("button", { name: /Add Player/i }).click();
  await expect(page.getByRole("button", { name: /Tara \(adult\)/i })).toBeVisible();

  // Select Adult + Single Mood + Spicy
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Relationships
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Safety & Vibe
  await page.getByRole("button", { name: /adult.*18\+ verified/i }).click();
  await page.getByRole("button", { name: /Single Mood/i }).click();
  await page.getByRole("button", { name: /Spicy \(18\+\)/i }).click();

  // Choose Games: Most Likely To requires 3+ players, so it must be disabled and Next must stay disabled
  await page.getByRole("button", { name: /^Next$/i }).click();
  await expect(page.getByRole("button", { name: /Most Likely To/i })).toBeDisabled();
  await expect(page.getByRole("button", { name: /^Next$/i })).toBeDisabled();

  // Go back to Step 1 and add a guest -> caps to normal and strips spicy
  await page.getByRole("button", { name: /^Back$/i }).click(); // -> Safety & Vibe
  await page.getByRole("button", { name: /^Back$/i }).click(); // -> Relationships
  await page.getByRole("button", { name: /^Back$/i }).click(); // -> Select Players
  await page.getByPlaceholder("Guest name").fill("GuestKid");
  await page.getByRole("button", { name: /Add Guest/i }).click();

  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Relationships
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Safety & Vibe
  await expect(page.getByRole("button", { name: /Spicy \(18\+\)/i })).toBeDisabled();
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Choose Games
  await page.getByRole("button", { name: /Never Have I Ever/i }).click();
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Rotation & Mode
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Review & Launch
  await expect(page.getByText(/NORMAL/)).toBeVisible();
  await expect(page.getByText(/Single — funny/)).toBeVisible();
  await expect(page.getByText(/never_have_i_ever/)).toBeVisible();
  await page.getByRole("button", { name: /Start Session/i }).click();
  await page.waitForURL(/\/play\/.+/);
  await expect(page.getByText(/Round 1/i)).toBeVisible();
});

test("reviewer can facilitate a saved-group draft playtest", async ({ page }) => {
  const fixtureApi = process.env.PLAYWRIGHT_STUDIO_FIXTURE_API;
  test.skip(!fixtureApi, "Requires the isolated reviewer and saved-group fixture");
  const login = await page.request.post(`${fixtureApi}/auth/login/`, {
    data: { email: "studio-fixture@afterhours.test", password: "IsolatedFixturePassword42!" },
  });
  expect(login.ok()).toBe(true);
  await page.goto("/admin");
  await page.getByRole("button", { name: "Open Draft Playtest Deck" }).click();
  await page.getByLabel("Playtest group").selectOption({ label: "Fixture table" });
  await expect(page.getByText(/Mira, pocket trumpet|Sam, pocket trumpet/)).toBeVisible();
  await expect(page.getByText("Desk-sized tuba", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Start 10s timer" }).click();
  await expect(page.getByRole("timer")).toBeVisible();
  await expect(page.getByRole("dialog", { name: "Draft playtest" })
    .getByRole("button", { name: "Approve", exact: true })).toHaveCount(0);
  await page.getByText("Optional playtest feedback").click();
  await page.getByRole("group", { name: "Was it entertaining?" }).getByRole("radio", { name: "Yes" }).check();
  await page.getByRole("button", { name: "Send feedback" }).click();
  await expect(page.getByText("Feedback saved.")).toBeVisible();
});
