# After Hours for Android

A pass-the-phone party game that works with no internet at all. All 12 games and the full 15,000-card library are
inside the app.

## Install

1. Download `after-hours-<version>.apk` from the [latest release](https://github.com/aryan-nmaurya/After-Hours/releases/latest).
2. Open it on the phone. Android asks you to allow installs from your browser or file manager; allow it for this one.
3. Open **After Hours**. The first launch takes a little longer while the cards are unpacked.

Needs Android 8.0 or newer on a 64-bit phone. To check the download, compare its SHA-256 with `SHA256SUMS.txt` on the
release page:

```powershell
Get-FileHash .\after-hours-1.0.2.apk -Algorithm SHA256
```

## What works offline, and what does not

| Works in the app, with no internet | Needs the web version (optional) |
|---|---|
| Single Phone: all 12 games, 13 moods, intensity and age rules | TV display screen |
| Multi Phone: same Wi-Fi or mobile hotspot (host + joiners) | Online accounts & data export |
| Room discovery (mDNS/NSD), QR code join, manual IP fallback | Content studio (review and approval) |
| Players, relationships, saved groups, history, pause, resume | |
| Sound, vibration, light and dark | |

Permissions are strictly for local Wi-Fi/hotspot multiplayer, optional QR scanning, and vibration (`INTERNET`,
`ACCESS_NETWORK_STATE`, `ACCESS_WIFI_STATE`, `CHANGE_WIFI_MULTICAST_STATE`, optional `CAMERA`, `VIBRATE`). There is
no cloud backend, no analytics server, and no account required. Cloud backup is off; uninstalling removes players and history.

## 1.1.0 (2026-12-25)

Major gameplay, UI/UX, content, and local multiplayer overhaul:
- Prominent player turn banner, dedicated skippable turn transitions, and redesigned interactions for all 12 games.
- Plain-English simplification across the 15,000-card library (713 cards improved, zero duplicates, quotas preserved).
- Full **Multi Phone** local multiplayer mode over the same Wi-Fi network or mobile hotspot — host phone runs an embedded
  RFC 6455 WebSocket + HTTP server with mDNS room discovery, QR code invites, per-player secret/vote privacy filtering,
  reconnection tokens, and automatic age/maturity capping. No internet required.
- Note: Physical-device testing across multiple Android phones and human playtesting remain pending before promoting from
  prerelease to stable public release.

## How it is built

The web app is exported as static files and wrapped with [Capacitor](https://capacitorjs.com). The same Django code
that runs the website runs inside the app through [Chaquopy](https://chaquo.com/chaquopy/): the screens call it
directly, with no server, socket or port. So card selection, relationship and age filtering, consent and no-repeat
rules are the same code as on the web, not a second implementation.

| Piece | Where |
|---|---|
| Native project, engine plugin, immersive mode | `frontend/android/` |
| Offline settings and bridge | `backend/afterhours/mobile*.py` |
| Card database packager (approved cards only, no people's data) | `backend/scripts/build_mobile_content.py` |
| One-command build | `scripts/build_android.py` |
| Icons and splash from `frontend/assets/app-icon.webp` | `frontend/scripts/make-icons.mjs` |

## Build it yourself

Needs JDK 21, the Android SDK (platform 37), Node 24 or newer, Python 3.14 and the backend's requirements. Gradle
downloads itself.

```powershell
$env:JAVA_HOME = "C:\Users\aryan\Android\jdk21"
```

```powershell
$env:ANDROID_HOME = "C:\Users\aryan\Android\Sdk"
```

```powershell
python scripts/build_android.py
```

`--debug` builds without a release key. `--pilot` packages the small pilot card set, which is what CI does because the
full library database is not in git. The full build reads approved cards from `backend/playtest.sqlite3`
(`--content` to change) and refuses fewer than 15,000.

### Release signing

The key is **not** in the repository. The build reads `%USERPROFILE%\Android\signing\signing.properties` (or the path
in `AFTERHOURS_SIGNING`):

```
storeFile=C:/path/to/release.jks
storePassword=...
keyAlias=afterhours
keyPassword=...
```

**Back up that folder.** Android only accepts an update signed with the same key; if it is lost, players must
uninstall and lose their history. Raise `versionCode` and `versionName` in `frontend/android/app/build.gradle` for
each release. An update keeps the player's database and therefore its original cards; refreshing the cards of an
installed app is not implemented yet.

## 1.0.2 (released 2026-12-24)

1.0.2 fixes what the owner found on a Samsung phone and adds what had been left out: the keyboard no longer covers
fields, long names stay on screen, buttons sit above the tab bar, relationships are set by tapping two faces, rounds
(including no limit) and illustrated moods are chosen before Start, players and groups can be edited, and Back closes
pop-ups. It installs over 1.0.0 and keeps players and history.

Checked on the emulator set like a small phone (360 dp wide, three-button navigation, large text) with five long
names: 37 screens with nothing off screen, cut off or under the tab bar; 20 of 20 game flows. Version 1.0.0 missed
these because it was only checked at the emulator's default size. Version 1.0.2 has not been run on a physical phone.

## Verified for 1.0.0 (2026-12-24)

On an Android 15 emulator (x86_64, Pixel 6 profile) in airplane mode:

- The signed release installs and starts offline.
- Debug build of the same code, driven automatically: add players and play through the screens; pause, resume, end,
  results; a round of each of the 12 games, with reveals; a teenager capping the room and adult moods refused;
  force-stop then resume; back button; leaving and returning; landscape. 20 of 20 passed with no page errors.
- Vibration calls reached the device's vibrator service.

| Measure | Value |
|---|---|
| APK size | 66 MB |
| Cold start to first screen drawn (emulator) | about 0.6 s |
| Next question, on device (30 rounds) | median 34 ms, 95th percentile 38 ms |
| Memory (PSS) after playing every game | 173 MB |

**Not verified:** a physical phone (the arm64 build has not been run on one), audible sound (the emulator ran muted),
and battery use.
