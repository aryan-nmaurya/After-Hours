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
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Vibe
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Games
  await page.getByRole("button", { name: /Start Session/i }).click();

  // 3. Active Gameplay Stage
  await page.waitForURL(/\/play\?id=.+/);
  await expect(page.getByText(/Round 1/i).first()).toBeVisible();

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
  await expect(page.getByText(/Round 2/i).first()).toBeVisible();

  // Pause and resume
  await page.getByRole("button", { name: /Pause session/i }).click();
  await expect(page.getByRole("heading", { name: /Session Paused/i })).toBeVisible();
  await page.getByRole("button", { name: /Resume/i }).click();
  await expect(page.getByRole("button", { name: /Pause session/i })).toBeVisible();
  await expect(page.getByText(/Round 2/i).first()).toBeVisible();

  // End session & verify leaderboard
  await page.getByRole("button", { name: /End session/i }).click();
  await page.getByRole("button", { name: /Yes, show the winners/i }).click();
  await expect(page.getByRole("heading", { name: /Session Complete/i })).toBeVisible();
});

test("offline classic mode runs locally without server", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/offline");
  await page.getByRole("button", { name: /Start Offline Game/i }).click();
  await expect(page.getByText(/Offline/i)).toBeVisible();
  await page.getByRole("button", { name: /^TRUTH$/i }).click();
  await page.getByRole("button", { name: /^Next Round$/i }).click();
  await expect(page.getByText(/Round 2/i).first()).toBeVisible();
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
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Vibe

  // Select Mix Moods + Reckless card (Spicy disabled since normal mode)
  await expect(page.getByRole("button", { name: /Spicy \(18\+\)/i })).toBeDisabled();
  await page.getByRole("button", { name: /Mix Moods/i }).click();
  await page.getByRole("button", { name: /Reckless/i }).click();
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Games
  await page.getByRole("button", { name: /Start Session/i }).click();

  await page.waitForURL(/\/play\?id=.+/);
  await expect(page.getByText(/Round 1/i).first()).toBeVisible();

  // Mid-session Vibe drawer opens and switches to Surprise without losing round progress
  await page.getByRole("button", { name: /Adjust session moods/i }).click();
  await page.getByRole("button", { name: /^surprise$/i }).click();
  await page.getByRole("button", { name: /Apply Vibes/i }).click();
  await page.getByRole("button", { name: /Skip/i }).click();
  await expect(page.getByText(/Round 2/i).first()).toBeVisible();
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

  // Choose Adult + Single Mood + Spicy
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Vibe
  await page.getByRole("button", { name: /adult.*18\+ verified/i }).click();
  await page.getByRole("button", { name: /Single Mood/i }).click();
  await page.getByRole("button", { name: /Spicy \(18\+\)/i }).click();
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Games

  // Most Likely To needs 3+ players: it is disabled, pruned, and nothing can start
  await expect(page.getByRole("button", { name: /Most Likely To/i })).toBeDisabled();
  await expect(page.getByRole("button", { name: /Start Session/i })).toBeDisabled();
  await page.getByRole("button", { name: /Never Have I Ever/i }).click();

  // Back to the players: adding a guest caps to normal and strips spicy
  await page.getByRole("button", { name: /^Back$/i }).click(); // -> Vibe
  await page.getByRole("button", { name: /^Back$/i }).click(); // -> Players
  await page.getByPlaceholder("Guest name").fill("GuestKid");
  await page.getByRole("button", { name: /Add Guest/i }).click();

  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Vibe
  await expect(page.getByRole("button", { name: /Spicy \(18\+\)/i })).toBeDisabled();
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Games
  await expect(page.getByTestId("setup-summary")).toContainText(/normal · Funny · Never Have I Ever/i);
  await page.getByRole("button", { name: /Start Session/i }).click();
  await page.waitForURL(/\/play\?id=.+/);
  await expect(page.getByText(/Round 1/i).first()).toBeVisible();
});

test("pass-the-phone votes are collected from every player and can be revealed", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/offline");
  await page.getByRole("button", { name: /Never Have I Ever/i }).click();
  await page.getByRole("button", { name: /Start Offline Game/i }).click();
  for (const choice of ["Have", "Never", "Have"]) {
    await page.getByRole("button", { name: choice, exact: true }).click();
  }
  await page.getByRole("button", { name: "Reveal Totals (3)" }).click();
  await expect(page.getByText("I Have", { exact: true })).toBeVisible();

  await page.goto("/offline");
  await page.getByRole("button", { name: /Would You Rather/i }).click();
  await page.getByRole("button", { name: /Start Offline Game/i }).click();
  for (let voter = 0; voter < 3; voter++) {
    await page.locator("main button.paper.text-left").first().click(); // option A, not a voter face
  }
  await page.getByRole("button", { name: "Reveal Split (3)" }).click();
  await expect(page.getByText("100%")).toBeVisible();
});

test("relationships name both people, and a session can run until stopped", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 740 });
  await page.goto("/players");
  const names = ["Jasmine Kapoorsingh", "Umberto Vallabriga", "Shreyanka Vishwanathan"];
  for (const name of names) {
    await page.getByPlaceholder("e.g. Aarav").fill(name);
    await page.getByPlaceholder("e.g. 22").fill("24");
    await page.getByRole("button", { name: /Save Player/i }).click();
    await expect(page.getByTestId("player-card-name").filter({ hasText: name })).toBeVisible();
  }

  await page.goto("/setup");
  for (const name of names) await page.getByRole("button", { name: `${name} (unknown)` }).or(page.getByRole("button", { name: `${name} (adult)` })).click();
  await page.getByRole("button", { name: `Connect ${names[0]}` }).click();
  await page.getByRole("button", { name: `Connect ${names[1]}` }).click();
  await expect(page.getByRole("group", { name: "Jasmine and Umberto" })).toBeVisible();
  await page.getByRole("button", { name: "Couple", exact: true }).click();
  await expect(page.getByRole("list", { name: "Saved connections" })).toContainText("Jasmine and Umberto");

  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Vibe
  await page.getByRole("button", { name: /^Next$/i }).click(); // -> Games
  await page.getByRole("button", { name: "Until we stop" }).click();
  await page.getByRole("button", { name: /Start Session/i }).click();
  await page.waitForURL(/\/play\?id=.+/);
  await expect(page.getByText("Round 1", { exact: true })).toBeVisible();
});

test("long names never push a screen sideways", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 700 });
  await page.goto("/players");
  for (const name of ["Bartholomew Featherstonehaugh", "Persephone Quillington"]) {
    await page.getByPlaceholder("e.g. Aarav").fill(name);
    await page.getByRole("button", { name: /Save Player/i }).click();
    await expect(page.getByTestId("player-card-name").filter({ hasText: name })).toBeVisible();
  }
  await page.goto("/groups");
  await page.getByLabel("Group name").fill("The Extraordinarily Long Saturday Night Committee");
  await page.getByRole("button", { name: /Bartholomew/ }).click();
  await page.getByRole("button", { name: /Persephone/ }).click();
  await page.getByRole("button", { name: "Save Group" }).click();
  await expect(page.getByRole("heading", { name: /Extraordinarily/ })).toBeVisible();

  // The page hides sideways overflow, so measure the elements themselves.
  for (const route of ["/home", "/players", "/groups", "/setup", "/history"]) {
    await page.goto(route);
    await page.waitForLoadState("networkidle");
    const sticking = await page.evaluate(
      () =>
        [...document.querySelectorAll("main *")].filter((el) => {
          for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
            if (getComputedStyle(p).overflowX !== "visible") return false;
          }
          return el.getBoundingClientRect().right > window.innerWidth + 1;
        }).length
    );
    expect(sticking, route).toBe(0);
  }
});

test("a player and a group can be edited", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/players");
  for (const name of ["Nila", "Omar"]) {
    await page.getByPlaceholder("e.g. Aarav").fill(name);
    await page.getByPlaceholder("e.g. 22").fill("30");
    await page.getByRole("button", { name: /Save Player/i }).click();
    await expect(page.getByTestId("player-card-name").filter({ hasText: name })).toBeVisible();
  }
  await page.getByRole("button", { name: "Edit Nila" }).click();
  const sheet = page.getByRole("dialog", { name: "Edit player" });
  await sheet.getByLabel("Name", { exact: true }).fill("Nilanjana");
  await sheet.getByLabel(/^Age/).fill("16");
  await sheet.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByTestId("player-card-name").filter({ hasText: "Nilanjana" })).toBeVisible();
  await expect(page.getByRole("listitem").filter({ hasText: "Nilanjana" })).toContainText("teen");

  await page.goto("/groups");
  await page.getByLabel("Group name").fill("Duo");
  await page.getByRole("button", { name: /Nilanjana/ }).click();
  await page.getByRole("button", { name: /Omar/ }).click();
  await page.getByRole("button", { name: "Save Group" }).click();
  await page.getByRole("button", { name: "Edit Duo" }).click();
  await page.getByLabel("New group name").fill("Night Owls");
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByRole("heading", { name: "Night Owls" })).toBeVisible();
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
