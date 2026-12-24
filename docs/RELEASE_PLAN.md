# Final transformation: UI/UX, performance, Android release

Owner directive of 2026-12-24. Start point: commit `eb50e90` (15,000-card library and mood retrieval complete, CI
green). Work on `main`, commit and push verified steps, check CI after each push. This file is the resume point.

## Owner decisions (2026-12-24)
- Download Android tools into the user folder: command-line tools, SDK platform and build tools, emulator with one
  system image, JDK 21, Gradle (about 3 GB; Android SDK licence accepted by the owner).
- Signing key: Claude creates the key and a random password OUTSIDE the repository; owner backs that folder up.
- Release: PUBLISH the GitHub Release publicly with the APK (owner knows the repo is public and the APK contains the
  15,000 cards, adult ones included). Still: no secrets or credentials in git or in the APK.

## 1. UI/UX transformation
Audit every page, component and workflow first. Then a premium, playful, entertainment-first identity, not an
enterprise dashboard.
- Mobile-first; expressive type with clear hierarchy; consistent dark and light themes; gradients and accents per
  game; a distinct identity AND interaction pattern for each of the 12 games; icons, player avatars, mood art.
- Consistent spacing, buttons, cards, inputs, dialogs; micro-interactions; smooth page and card transitions; haptics
  and optional sound; accessible contrast, touch targets, reduced motion.
- Avoid: SaaS dashboards, excess borders and cards, technical words, excess gradients, distracting animation.
- Screens: home/discovery, game library, setup, players, relationships, saved groups, moods, intensity/content,
  mixed games, room create/join, live gameplay, truth-or-dare choice, voting and group challenges, couple vs couple,
  timed challenges, round transitions and results, history, settings, admin content studio (kept apart from player
  screens).
- Gameplay: full-screen where apt, large question type, expressive player indicators, card reveals, intuitive voting,
  clear timers, subtle celebrations. Animation never delays play.
- Onboarding: fewer steps; quick play, resume last session, saved-group shortcuts; advanced options only when
  needed; visual player selection, simple relationship setup. Keep every safety, consent and eligibility rule.

## 2. Performance
Profile development AND production builds BEFORE changing: route transitions, API latency, query counts and times,
bundle sizes, render cost, request waterfalls, cold and warm load, retrieval latency, mobile.
Use prefetching, persistent layouts, query caching, deduplication, safe optimistic updates, lazy loading, less client
JS, fewer re-renders and requests, indexes, question prefetch, local caching/offline, GPU-friendly motion. No fake
loading animations.
Targets under documented test conditions: feedback 50 ms; cached navigation 100 ms; uncached 300 ms; cached
question 100 ms; 60 FPS. Report measured before/after with median and p95. Never claim unmeasured results.

## 3. Android app
Evaluate Capacitor first; verify fit with Next.js, server routes, auth and offline before committing to it. Not a
WebView pointing at a dev server.
Needs: production build, app name and package id, icon and splash, back button, immersive gameplay, safe areas,
portrait and landscape, haptics, audio, lifecycle and session recovery, secure auth and storage, network failure
handling, minimal permissions.
Offline pass-the-phone play with the packaged library and a local engine preserving: 12 games, 13 moods,
relationship-aware retrieval, age/adult restrictions, consent and intensity rules, no repeats, profiles and saved
groups, history and recovery. Say clearly what needs the hosted backend.

## 4. Release engineering
Reproducible SDK/Gradle setup; signed release APK; install on emulator; test full flows, airplane mode, recovery,
navigation, sound, vibration; measure APK size, memory, startup; GitHub Actions build where apt; versioned GitHub
Release with APK, notes, SHA-256 and install steps.

## 5. QA and deliverables
Keep the library and all gameplay. Backend, frontend, browser and Android tests. Screenshots of every page at
desktop and mobile sizes, inspected and fixed. No safety regressions. Update README, status, architecture,
performance report, Android install guide. An APK that only builds is not finished: it must install, launch and
support the advertised play.

## Facts at the start
- Repository is PUBLIC. This PC had no Android SDK/Studio/Gradle; Java 25 only; Node 24; `gh` installed; 249 GB free.
- Frontend: Next.js 15 with `output: standalone`; about 3,200 lines of pages in `frontend/app`; components in
  `frontend/components`, offline pack in `frontend/features/games/pilotPack.ts`.
- Dev servers: `.claude/launch.json` (backend 8000, frontend 3000). `backend/playtest.sqlite3` has all cards
  approved (gitignored); `backend/db.sqlite3` has 14,953 drafts and 47 approved.

## Progress
(update as work lands)

2026-12-24
- DONE: screen audit in `docs/UI_AUDIT.md` (from code reading, not yet visually checked). Its section 0 lists 18
  defects to fix during the rebuild, not merely restyle.
- DONE: baseline in `docs/PERFORMANCE_BASELINE.md`. The production build is already near the navigation targets;
  `next dev` is the largest source of slowness. Measurement scripts: copy kept outside the repo in
  `Documents/AfterHours-backups/perf-scripts/` (re-run them for the "after" numbers).
- DONE: JDK 21 in `C:\Users\aryan\Android\jdk21`, Android SDK 35 + emulator + x86_64 image in
  `C:\Users\aryan\Android\Sdk` (about 5.7 GB). `JAVA_HOME`/`ANDROID_HOME` are not set system-wide: set per command.
  Gradle comes from the project wrapper once the Android project exists.
- DONE: design system and all screens; speed fixes (PERFORMANCE_REPORT.md); no em dashes anywhere (owner's rule);
  owner's app icon (`frontend/assets/app-icon.webp`); Android app, signed release, emulator tests (ANDROID.md).
  Signing key: `C:\Users\aryan\Android\signing` (back it up).
- Release: GitHub Release `v1.0.0`.
- 2026-12-24 (evening): owner tested 1.0.0 on a Samsung phone and sent screenshots. Fixed and pushed (`7126d18`), APK
  `dist/after-hours-1.0.1.apk` given to them: keyboard overlap, names off screen, buttons under the tab bar,
  relationship picking, rounds, moods before games, blank screen after reload. 1.0.1 is NOT published: ask first.
- Now: left-out pieces (edit player/group, Back closes pop-ups, transitions, Content Studio redesign).
- Phone check: emulator `wm density 480`, `font_scale 1.15`, three-button navigation.
- DONE: left-out pieces built; 1.0.2 (versionCode 3) in `dist/`, not published. Publishing it needs the owner's yes.
- RELEASED: `v1.0.2` published on 2026-12-24 on the owner's instruction; anonymous download verified.
