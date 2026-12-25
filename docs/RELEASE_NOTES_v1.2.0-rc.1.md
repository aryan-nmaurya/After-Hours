# After Hours v1.2.0-rc.1 (Prerelease)

> **Prerelease Notice:** This build passes all automated backend, frontend, Playwright, security, content-integrity, and APK signing checks. It is marked as a **prerelease** until physical multi-phone Android hotspot testing and real-world human playtesting (3+ groups) are completed.

## What's New

### Seamless Upgrades (No Lost History!)
- Upgrading from `v1.0.2` or `v1.1.0` now **automatically refreshes the bundled 15,000 plain-English question library** inside your existing device database while keeping **100%** of your players, relationships, saved groups, scores, and game history intact.

### Flaky Wi-Fi Reliability Fix
- Fixed session-wide `idempotency_key` deduplication so retried round-finishing actions (`skip`, `complete`, `pick_option`, `judge`, etc.) over spotty hotspot Wi-Fi never double-advance a round.

### Highlights Included from 1.1.0
- **Clear turns & 12 redesigned games**: Prominent `YOUR TURN` / `[NAME]'S TURN` banner, avatars, skippable turn transitions, vote progress bars, urgent countdown rings, and step pills.
- **15,000 plain-English questions**: Zero Hindi/Hinglish, zero exact or near duplicates, exact quotas (`2,400` normal / `4,800` teen / `4,800` adult / `3,000` adult couples).
- **Local Wi-Fi / Hotspot Multi Phone**: Host creates a room directly on Android (embedded RFC 6455 WebSocket + HTTP server, mDNS auto-discovery, QR invites, manual IP fallback, reconnect tokens, per-viewer privacy filtering, and automatic age capping). No internet or cloud required.

## Install
1. Download `after-hours-1.2.0.apk` below (Android 8.0+, 64-bit).
2. Verify SHA-256 against `SHA256SUMS.txt`:
   ```powershell
   Get-FileHash .\after-hours-1.2.0.apk -Algorithm SHA256
   ```
3. Open the APK on your phone and install.

## Feedback & Testing Kits
- Printable playtest sheet: `docs/playtest/PRINTABLE_PLAYTEST_SHEET.md`
- Multi-phone device matrix: `docs/playtest/MULTI_PHONE_DEVICE_MATRIX.md`
