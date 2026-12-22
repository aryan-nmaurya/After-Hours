# After Hours — Responsive Layout Specification

Supports `320px` through `1920px+` CSS width, portrait and landscape, `dvh` viewport units, `env(safe-area-inset-*)`, zero horizontal overflow, and zero hidden primary CTAs.

| Surface | Mobile (`320–767px`) | Tablet (`768–1023px`) | Desktop (`1024–1920px+`) |
|---|---|---|---|
| **Shell Nav** | Fixed bottom tab bar (`Home`, `Games`, `Players`, `History`) | Compact bottom/rail nav | Persistent left sidebar (`240px`) + `Groups`, `Settings`, `Admin` |
| **Home** | Quick-start hero, Resume card, Recent Groups strip, 1–2 col Game cards | 2-column grid | Split hero + Recent Sessions panel + 3–4 col Game library |
| **Setup Wizard** | 1 step per screen, sticky bottom `Back` / `Next` bar | Centered wizard (`max-w-2xl`) | Two-column wizard: active step left, live Session Summary & Eligibility rail right |
| **Gameplay Stage** | Full-bleed `100dvh` card, thumb-zone bottom controls | Centered card (`max-w-xl`) | Centered large card stage + optional Player Turn/Score rail |
| **Settings / Modals** | Bottom sheet drawer | Centered modal dialog | Centered dialog or side drawer |
| **Results** | Vertical summary cards + Replay CTA | 2-col metrics + player highlights | Responsive bento grid + Replay / Save Group actions |

## Verified Viewport Matrix
Tested via Playwright at: `320×568`, `375×812`, `390×844`, `768×1024`, `1024×768`, `1440×900`, `1920×1080`.
