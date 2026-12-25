# After Hours — Multi Phone Physical Device Test Matrix

Test with **2–5 real Android phones** (different brands/Android versions where possible). Record actual pass/fail + latency feel + model notes.

## Devices Tested
| Slot | Phone Model | Android Version | RAM | Role |
|---|---|---|---|---|
| Phone A | | | | Host (Hotspot ON) |
| Phone B | | | | Joiner (QR scan) |
| Phone C | | | | Joiner (mDNS discovery) |
| Phone D | | | | Joiner (Manual IP:Port) |
| Phone E | | | | Joiner (Reconnect test) |

## Core Network & Sync Checklist
| # | Scenario | Expected Result | Pass/Fail | Notes |
|---|---|---|---|---|
| 1 | Host turns on mobile hotspot (mobile data OFF); others join | Zero internet needed; all phones connect | | |
| 2 | Host creates room; others join via **QR code** | Instant join with name/avatar/age badge | | |
| 3 | Others join via **auto-discovery (mDNS/NSD)** | Room appears under "Nearby rooms" | | |
| 4 | Others join via **manual IP:Port** fallback | Connects cleanly if mDNS is blocked | | |
| 5 | All phones on home Wi-Fi **without internet** | Same smooth join and gameplay | | |
| 6 | Joining teen/unverified player joins an Adult host lobby | Room automatically caps to `teen`/`normal`; Spicy locks | | |
| 7 | Host starts game; active player sees **`YOUR TURN`** | Others see **`[NAME]'S TURN`** / waiting state | | |
| 8 | Voting games (`NHIE`, `MLT`, `WYR`, `WAO`) | Votes sync live; **totals/choices hidden until Reveal** | | |
| 9 | Secret games (`Two Truths`, `Friendship Test`) | Lie index & secret answer stay **hidden before Reveal** | | |
| 10 | Timed games (`5 Second Rule`, `Rapid Fire`) | Deadlines match across phones (within ~1 s) | | |
| 11 | One player **locks phone** & unlocks 30 s later | Reconnects automatically with same name & score | | |
| 12 | One player **backgrounds app** & returns | Latest round snapshot restores without duplicate player | | |
| 13 | One player toggles Wi-Fi OFF/ON mid-game | Shows "Reconnecting…" then resumes cleanly | | |
| 14 | Non-host tries to trigger Skip/Reveal/Finish | Blocked (host-only controls hidden/rejected) | | |
| 15 | Host locks room; new phone tries to join | Rejected with friendly "Room is locked" message | | |
| 16 | Host removes (kicks) a player | Kicked phone returns cleanly to Join screen | | |
| 17 | Host temporarily disconnects | Clients show reconnecting banner; no crash | | |
| 18 | Upgrade from `v1.0.2` → `v1.2.0` | Players, groups & history kept; simplified questions active | | |

## All 12 Games in Multi Phone Mode
| Game | 2p OK | 3–5p OK | Sync Clean | Notes |
|---|---|---|---|---|
| Truth or Dare | | | | |
| Never Have I Ever | | | | |
| Most Likely To | N/A (min 3) | | | |
| Would You Rather | | | | |
| This or That | | | | |
| Rapid Fire | | | | |
| 5 Second Rule | | | | |
| Hot Seat | | | | |
| Finish the Sentence | | | | |
| Two Truths and a Lie | | | | |
| Friendship Test | | | | |
| Wrong Answers Only | | | | |

## Hardware & Stability Observations (Phase 4)
- Cold start time (first launch vs warm launch): `________ s`
- Next-round tap-to-paint feel: `________`
- Animation smoothness (60 FPS? any jank?): `________`
- Peak memory / warmth / battery after 20–30 min play: `________`
- Android hardware / hotspot client-isolation issues observed: `________`
