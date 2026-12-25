# After Hours v1.2.0 — Release Readiness Report

Date: 2026-12-25. Honest status snapshot separating **verified automated checks** from **pending real-world human & device gates**.

## Release Status: Ready for **Prerelease (`v1.2.0-rc.1`)** — Hold **Stable Public Release**

| Gate | Status | Evidence |
|---|---|---|
| 15,000 cards present inside APK | ✅ Verified | Extracted `assets/content.sqlite3` from APK (`sha256: 3096d3aab55f0f53...`) |
| Exact 4 content quotas | ✅ Verified | `normal: 2,400`, `teen: 4,800`, `adult: 4,800`, `rel: 3,000` |
| All 12 games & 13 moods present | ✅ Verified | All 12 slugs and 13 primary moods populated |
| English-only (0 Hindi / 0 Hinglish) | ✅ Verified | `0` Devanagari chars, `0` Hinglish token hits |
| Zero exact / near duplicates | ✅ Verified | `0` exact duplicates, `0` ≥0.65 Jaccard near-duplicates |
| Safety / age / family protection | ✅ Verified | `0` spicy/contact cards in `normal`/`teen`; family pair safeguards tested |
| Upgrade preserves data & refreshes cards | ✅ Fixed & Verified | Added atomic `refresh_cards()` + `content.version` stamp ([test_mobile_content_upgrade.py](../backend/tests/test_mobile_content_upgrade.py)) |
| Idempotent retry across round transitions | ✅ Fixed & Verified | Fixed `round__session=session` lookup in `apply_round_action` |
| APK signing, permissions & no debug flag | ✅ Verified | V2 signed (`CN=After Hours`), `debuggable` absent, 0 secrets inside APK |
| Redistribution rights | ✅ Verified | MIT license kept at `content/external/party-game-sentences/raw/LICENSE` |
| Owner approval in live `backend/db.sqlite3` | ⏳ Owner action | `db.sqlite3` still has 14,954 drafts / 47 approved (`playtest.sqlite3` & APK have all 15,000 approved) |
| Physical-device Multi Phone testing (2–5 phones) | ⏳ Pending | Use [MULTI_PHONE_DEVICE_MATRIX.md](playtest/MULTI_PHONE_DEVICE_MATRIX.md) |
| Real-world human playtesting (3+ groups) | ⏳ Pending | Use [PRINTABLE_PLAYTEST_SHEET.md](playtest/PRINTABLE_PLAYTEST_SHEET.md) |

## Exact Actions Needed From Owner Before Stable `v1.2.0`
1. Install `after-hours-1.2.0.apk` on **2–5 actual Android phones** (including one upgrading over `v1.0.2`).
2. Complete [MULTI_PHONE_DEVICE_MATRIX.md](playtest/MULTI_PHONE_DEVICE_MATRIX.md) on a real **mobile hotspot** and **no-internet Wi-Fi**.
3. Run **3+ real group playtests** with [PRINTABLE_PLAYTEST_SHEET.md](playtest/PRINTABLE_PLAYTEST_SHEET.md) and log scores in `feedback_log_template.csv`.
4. Send back any P0/P1/P2 findings so they can be fixed before promoting `v1.2.0-rc.1` to the stable public release.
5. Run `python manage.py approve_library --reviewer YOUR_NAME --commit --confirm 15000` on `backend/db.sqlite3` if deploying the web backend.
