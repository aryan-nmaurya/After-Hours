# After Hours — UI/UX Design System

## 1. Brand Identity
**After Hours** feels like a curated late-night lounge & social card table — energetic, tactile, expressive, and never sterile or spreadsheet-like.

## 2. Color Tokens
| Token | Dark (Default) | Light Theme | Usage |
|---|---|---|---|
| `--bg-canvas` | `#0D0D14` | `#F7F6FB` | Primary viewport canvas |
| `--bg-surface` | `#181821` | `#FFFFFF` | Cards, bottom sheets, panels |
| `--bg-elevated` | `#222230` | `#EFEFF6` | Interactive pills, nested cards |
| `--text-primary` | `#F8FAFC` | `#111118` | Headings, prompt copy (WCAG AA >= 7:1) |
| `--text-secondary` | `#B4B8CC` | `#4A4E69` | Metadata, hints (WCAG AA >= 4.5:1) |
| `--accent-violet` | `#8B5CF6` | `#7C3AED` | Primary CTA, active mode |
| `--accent-pink` | `#EC4899` | `#DB2777` | Dare / romantic / high-energy highlights |
| `--accent-teal` | `#14B8A6` | `#0D9488` | Truth / safe / confirmation states |
| `--accent-amber` | `#F59E0B` | `#D97706` | Timers, warnings, adult badge |
| `--border-subtle` | `rgba(255,255,255,0.10)` | `rgba(17,17,24,0.10)` | Card dividers & outlines |

## 3. Typography & Spacing
- **Display:** `Space Grotesk` (headings, game titles, round counters).
- **UI / Body:** `Inter` (controls, prompts, readable card body).
- **UI / Body:** `Inter` (controls, prompts, readable English card body). Standalone Devanagari webfont loading removed alongside standalone Hindi removal.
- **Spacing Scale:** `4px / 8px / 12px / 16px / 24px / 32px`.
- **Touch Targets:** Minimum `44×44px` on all interactive controls.
- **Accessibility:** Color is never the sole state indicator (paired with icons + text labels). Supports `prefers-reduced-motion`, visible keyboard focus rings, ARIA live regions for round/timer announcements, and WCAG 2.2 AA contrast.

## 4. Core Component Primitives
- **Game Artwork Cards:** Custom SVG/gradient emblem per game (12 distinct color/icon signatures).
- **Prompt Stage Card:** High-legibility card showing the prompt, active mood pill, and optional animated Surprise Twist badge naturally without exposing upcoming mood sequences or relationship math; discreet `Skip`, `Decline`, and mid-session `Vibe` adjustment controls; subtle optionality reminder on physical-contact challenges (`"Optional — both partners must be willing"`).
- **Mood Mode Selector:** Mobile-first `Single Mood`, `Mix Moods`, and `Surprise Me` selector + interactive 13-mood cards (zero manual weight/cooldown knobs; `Spicy (18+)` disabled unless Adult mode is active).
- **Privacy Handoff Curtain:** Full-card opaque shield ("Pass the phone to [Name] — Tap to reveal") preventing shoulder-surfing in pass-and-play private rounds.
- **Discreet Boundary Controls:** Players can privately exclude topics or decline contact types without revealing who triggered the boundary.
