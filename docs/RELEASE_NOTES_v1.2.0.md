# After Hours 1.2.0 for Android

**Simple English. Crystal-clear turns. Offline Single Phone & local Wi-Fi / hotspot Multi Phone.**

> **Verification note:** All automated backend (`185/185`), frontend (`12/12` unit, `15/15` Playwright E2E), 531-round multi-player stress, security, content-integrity, and APK signing checks passed. Physical multi-phone hotspot testing (2–5 Android phones) and real-world group playtesting (3+ groups) remain open — please report any issues you hit!

## What's New in 1.2.0

### 1. Clearer Turns & Redesigned 12 Games
- Prominent **`YOUR TURN`** / **`[NAME]'S TURN`** / **`PAIR TURN`** / **`EVERYONE VOTES`** / **`EVERYONE PLAYS`** / **`COUPLE VS COUPLE`** banners with large avatars and player accent colors.
- Quick, skippable turn transitions between rounds and upgraded private handover screens.
- Dedicated interactions across all 12 games: Truth/Dare choice cards, vote progress bars & reveal breakdowns, instant pick toast in This or That, urgent countdown rings in Rapid Fire & 5 Second Rule, Hot Seat spotlight, highlighted blanks in Finish the Sentence, 3-step pills in Two Truths & Friendship Test, and sticky-note reveals in Wrong Answers Only.

### 2. Plain-English 15,000-Question Library
- Audited all **15,000** questions (`2,400` normal / `4,800` teen / `4,800` adult / `3,000` adult couples) and applied **892 editorial improvements** to remove difficult vocabulary, wordy prompts, British idioms, and near-duplicates.
- **Zero Hindi/Hinglish**, **zero exact or near duplicates**, and **zero safety violations**.
- **Seamless upgrades:** Upgrading over `v1.0.2` or `v1.1.0` automatically refreshes the bundled question library inside your existing database while preserving **100%** of your players, relationships, saved groups, scores, and history.

### 3. Local Wi-Fi / Hotspot Multi Phone Mode (Zero Internet / Zero Cloud)
- Host phone creates a room directly on Android (embedded RFC 6455 WebSocket + HTTP server) with a 6-character room code, QR code invite, mDNS auto-discovery, and manual IP:port fallback.
- Friends join on their own phones over the same Wi-Fi or mobile hotspot — **no internet, mobile data, accounts, or cloud server needed**.
- Per-viewer privacy filtering keeps secret answers and votes hidden before Reveal; room maturity automatically caps for younger or unverified joiners.
- Session-wide idempotency retry protection keeps rounds in sync over flaky Wi-Fi.

## Install
1. Download **`after-hours-1.2.0.apk`** below (Android 8.0 or newer, 64-bit, 62.7 MB).
2. Optional checksum check against `SHA256SUMS.txt`:
   ```powershell
   Get-FileHash .\after-hours-1.2.0.apk -Algorithm SHA256
   ```
   Expected SHA-256: `e3a6a920c019ea46f6a57515240bb83534be04fe29ee3057b62b952b1793bdb6`
3. Open the APK on your phone and allow install when prompted. Installs cleanly over `v1.0.2` and `v1.1.0`.

## Testing Kits
- Printable playtest sheet: [PRINTABLE_PLAYTEST_SHEET.md](https://github.com/aryan-nmaurya/After-Hours/blob/main/docs/playtest/PRINTABLE_PLAYTEST_SHEET.md)
- Multi-phone device matrix: [MULTI_PHONE_DEVICE_MATRIX.md](https://github.com/aryan-nmaurya/After-Hours/blob/main/docs/playtest/MULTI_PHONE_DEVICE_MATRIX.md)
