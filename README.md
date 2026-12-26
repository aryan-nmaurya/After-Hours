# After Hours

**A simple, fast, laugh-out-loud social party game for friends, couples, and families — all in plain English.**

<img src="frontend/public/icons/icon-192.png" alt="After Hours icon" width="112">

### [⬇ Download After Hours for Android (Latest Release)](https://github.com/aryan-nmaurya/After-Hours/releases/latest)

No account. No cloud server. No internet needed. Install the APK on Android 8.0+ (64-bit) and play right away.

---

## Why players love After Hours

- **12 distinct games** — Truth or Dare, Never Have I Ever, Most Likely To, Would You Rather, This or That, Rapid Fire, 5 Second Rule, Hot Seat, Finish the Sentence, Two Truths and a Lie, Friendship Test, and Wrong Answers Only.
- **13 moods** — Funny, Reckless, Savage, Romantic, Spicy (18+), Awkward, Deep, Chaotic, Competitive, Wholesome, Nostalgic, Icebreaker, and Mysterious.
- **15,000 plain-English questions** — Audited and simplified so everyone understands on the first read (zero Hindi/Hinglish, zero duplicates).
- **Crystal-clear turns** — Big player avatars, accent colors, unmistakable **`YOUR TURN`** / **`[NAME]'S TURN`** banners, and quick skippable round transitions.
- **Smart age & relationship safety** — Couples, siblings, family, friends, and 18+ rules are enforced automatically. Anyone can skip any question freely.

---

## Two ways to play

### Single Phone (Pass & Play)
1. Open After Hours and tap **Single Phone**.
2. Add your players (or pick a saved group) — or tap **Quick Play** to jump straight in.
3. Pass the phone around. Private choices automatically show a handover screen first.

Works **100% offline** with zero Wi-Fi or mobile data.

### Multi Phone (Same Wi-Fi or Mobile Hotspot)
Everyone plays on their own phone — **no internet, no cloud server, no accounts needed.**

**Host:**
1. Turn on your mobile hotspot (or connect everyone to the same Wi-Fi).
2. Open After Hours → **Multi Phone** → **Create Room**.
3. Share the **QR code** or 6-character **Room Code**.
4. Pick your games and moods, then tap **Start Party**.

**Friends:**
1. Connect to the host's hotspot or same Wi-Fi.
2. Open After Hours → **Multi Phone** → **Join Room**.
3. Tap the discovered room, scan the QR code, or enter the host's IP & port.
4. Enter your name and age, mark **Ready**, and play on your own phone!

> Secret answers and votes stay **hidden from every phone until Reveal**.

---

## Hotspot & Troubleshooting Guide

- **Can't see the host room automatically?** Tap **Scan Host QR Code**, or expand **Manual join details** on the host screen and enter the IP & port.
- **Public / café / college Wi-Fi doesn't connect?** Many routers block phone-to-phone traffic (client isolation). Turn on one phone's **mobile hotspot** instead (mobile data can be OFF).
- **Phone locked or disconnected mid-game?** Unlock and reopen After Hours — your player reconnects automatically with the same name and score.
- **Android install warning:** Android asks to allow installing from your browser or file manager for the downloaded APK. Verify integrity with `SHA256SUMS.txt` on the release page:
  ```powershell
  Get-FileHash .\after-hours-1.2.0.apk -Algorithm SHA256
  ```

---

## Privacy & Age Rating

- **Offline-first privacy:** No analytics server, no cloud accounts, no ad trackers, and no question answers ever leave your phones.
- **Local network only:** Multi Phone runs an embedded server directly on the host phone strictly while a room is open.
- **Age & content safety:** Rooms automatically cap maturity to the youngest or unverified player present. Spicy (18+) and consensual adult-couple cards never appear in Normal, Teen, or mixed-age rooms, and romantic/contact cards are blocked for family/sibling pairs.
- **Permissions:** Local Wi-Fi/hotspot networking (`INTERNET`, `ACCESS_NETWORK_STATE`, `ACCESS_WIFI_STATE`, `CHANGE_WIFI_MULTICAST_STATE`), optional `CAMERA` (QR scan only), and `VIBRATE` (haptics).

---

## Version History

- **1.2.0** — Latest public Android release: automatic card-library refresh on upgrades (keeps players & history), session-wide idempotency retry fix for flaky Wi-Fi, 531-round stress verification, release screenshots, and playtest/device kits. (Physical multi-phone & 3+ group human playtests remain open.)
- **1.1.0** — Turn clarity overhaul across all 12 games, plain-English 15,000-question audit, and native Android local Wi-Fi / hotspot Multi Phone mode.
- **1.0.2** — Layout fixes, keyboard handling, player/group editing, Back closing sheets, moods before games.
- **1.0.0** — Initial offline Android pass-the-phone release.

---

## Screenshots

| Home | Single Phone Setup | Gameplay |
|---|---|---|
| ![Home](docs/screenshots/home-mobile.png) | ![Setup](docs/screenshots/setup-mobile.png) | ![Gameplay](docs/screenshots/play-desktop.png) |

| Multi Phone Hub | Game Library |
|---|---|
| ![Multi Phone](docs/screenshots/multiplayer-mobile.png) | ![Games](docs/screenshots/games-mobile.png) |

---

## Developer Guide

- **Stack:** Next.js 15 (App Router, TypeScript), Tailwind v4, Motion, Zustand, TanStack Query, Capacitor 9 + Chaquopy (Android); Django 5, DRF, Channels, SQLite (local/device) / PostgreSQL (production).
- **Local web run:** `backend`: `python manage.py runserver` · `frontend`: `npm run dev`.
- **Android build:** `python scripts/build_android.py` (requires JDK 21, Android SDK, Node 24+, and `%USERPROFILE%\Android\signing\signing.properties` for release signing). See [docs/ANDROID.md](docs/ANDROID.md).
- **Tests:** Backend `ruff check . && pytest` · Frontend `npm run lint && npm run typecheck && npm test && npm run build && npm run test:e2e`.
- **Docs:** [Status](IMPLEMENTATION_STATUS.md) · [Release Readiness](docs/RELEASE_READINESS_1_2.md) · [Final Content Audit](docs/FINAL_QUESTION_QUALITY_AUDIT.md) · [Playtest Kit](docs/playtest/PRINTABLE_PLAYTEST_SHEET.md) · [Device Matrix](docs/playtest/MULTI_PHONE_DEVICE_MATRIX.md).
