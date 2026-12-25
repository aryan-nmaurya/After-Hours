import { cx } from "@/components/ui";
import type { MoodDefinition } from "@/features/games/pilotPack";

const INK = "#2a0f33";

/** One small drawing per mood: [background, artwork on a 48x48 canvas]. */
const ART: Record<string, [string, React.ReactNode]> = {
  funny: [
    "#ffc93c",
    <g key="g" fill="none" stroke={INK} strokeWidth="3" strokeLinecap="round">
      <path d="M12 20q4-5 8 0M28 20q4-5 8 0" />
      <path d="M13 27h22q-2 12-11 12T13 27z" fill={INK} />
      <path d="M19 36q5-5 10 0-5 4-10 0z" fill="#ff6b6b" stroke="none" />
    </g>,
  ],
  reckless: [
    "#ff5d73",
    <g key="g">
      <path d="M27 6 13 27h9l-3 15 16-23h-9z" fill="#fff3b0" stroke={INK} strokeWidth="2.5" strokeLinejoin="round" />
      <path d="M6 16h7M5 24h5M36 33h7" stroke="#fff" strokeWidth="3" strokeLinecap="round" />
    </g>,
  ],
  savage: [
    "#ff8a3d",
    <g key="g" fill="none" stroke={INK} strokeWidth="3" strokeLinecap="round">
      <path d="m11 17 10 3M28 16q5-4 9-1" />
      <circle cx="17" cy="24" r="2.5" fill={INK} />
      <circle cx="32" cy="23" r="2.5" fill={INK} />
      <path d="M15 35q11 3 19-5" />
    </g>,
  ],
  romantic: [
    "#ff7eb6",
    <g key="g" stroke={INK} strokeWidth="2.5" strokeLinejoin="round">
      <path d="M19 37C6 28 6 17 13 15c3-1 5 1 6 3 1-2 3-4 6-3 7 2 7 13-6 22z" fill="#ff2e63" />
      <path d="M34 28c-8-6-8-13-4-14 2-1 3 1 4 2 1-1 2-3 4-2 4 1 4 8-4 14z" fill="#fff" />
    </g>,
  ],
  spicy: [
    "#ffd2c2",
    <g key="g" strokeLinecap="round" strokeLinejoin="round">
      <path d="M33 15c6 14-6 27-24 25 10-3 12-9 13-18 1-6 6-9 11-7z" fill="#e5232e" stroke={INK} strokeWidth="2.5" />
      <path d="M33 15q0-7 7-9" fill="none" stroke="#2f9e44" strokeWidth="4" />
      <path d="M28 20q3 6-2 12" fill="none" stroke="#ff8787" strokeWidth="2.5" />
    </g>,
  ],
  awkward: [
    "#ffe08a",
    <g key="g" fill="none" stroke={INK} strokeWidth="3" strokeLinecap="round">
      <circle cx="16" cy="21" r="3" />
      <circle cx="30" cy="21" r="3" />
      <path d="M13 34q3-4 6 0t6 0 6 0" />
      <path d="M39 9q6 9 0 11-6-2 0-11z" fill="#6fc8ff" strokeWidth="2" />
    </g>,
  ],
  deep: [
    "#5468e0",
    <g key="g" fill="none" strokeLinecap="round">
      <path d="M31 7a12 12 0 1 0 8 17 10 10 0 0 1-8-17z" fill="#fff3b0" />
      <path d="M6 33q5-5 9 0t9 0 9 0 9 0M10 40q5-5 9 0t9 0 9 0" stroke="#fff" strokeWidth="3" />
    </g>,
  ],
  chaotic: [
    "#c04cfd",
    <g key="g">
      <path d="M24 24a3 3 0 0 1 6 0 7 7 0 0 1-14 0 11 11 0 0 1 22 0 15 15 0 0 1-30 0" fill="none" stroke="#fff" strokeWidth="3.5" strokeLinecap="round" />
      <path d="m9 5 2 5 5 2-5 2-2 5-2-5-5-2 5-2zM39 33l1.5 3.5L44 38l-3.5 1.5L39 43l-1.5-3.5L34 38l3.5-1.5z" fill="#fff3b0" />
    </g>,
  ],
  competitive: [
    "#22c7e8",
    <g key="g" stroke={INK} strokeWidth="2.5" strokeLinejoin="round">
      <path d="M15 9h18v9c0 7-4 11-9 11s-9-4-9-11z" fill="#ffc93c" />
      <path d="M15 12H8c0 7 3 9 8 9M33 12h7c0 7-3 9-8 9" fill="none" />
      <path d="M24 29v6m-8 6h16l-2-6H18z" fill="#ffc93c" />
    </g>,
  ],
  wholesome: [
    "#3ecf8e",
    <g key="g" strokeLinecap="round">
      <path d="M24 4v6M24 38v6M4 24h6M38 24h6M10 10l4 4M34 34l4 4M38 10l-4 4M14 34l-4 4" stroke="#fff3b0" strokeWidth="3.5" />
      <circle cx="24" cy="24" r="11" fill="#ffc93c" stroke={INK} strokeWidth="2.5" />
      <path d="M19 22h.1M29 22h.1M19 27q5 5 10 0" fill="none" stroke={INK} strokeWidth="3" />
    </g>,
  ],
  nostalgic: [
    "#a78bfa",
    <g key="g" stroke={INK} strokeWidth="2.5" strokeLinejoin="round">
      <rect x="6" y="12" width="36" height="25" rx="4" fill="#fff" />
      <rect x="11" y="17" width="26" height="11" rx="5" fill="#ffc93c" />
      <circle cx="17" cy="22.5" r="2.5" fill={INK} stroke="none" />
      <circle cx="31" cy="22.5" r="2.5" fill={INK} stroke="none" />
      <path d="m14 37 3-6h14l3 6" fill="#d8ccff" />
    </g>,
  ],
  icebreaker: [
    "#46bfd8",
    <g key="g" stroke={INK} strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round">
      <path d="m24 7 15 8v18l-15 8-15-8V15z" fill="#e3fbff" />
      <path d="m9 15 15 8 15-8M24 23v18" fill="none" />
      <path d="m19 11 5 6-4 3 4 3" fill="none" stroke="#1c7ed6" />
    </g>,
  ],
  mysterious: [
    "#5b3596",
    <g key="g" strokeLinejoin="round">
      <path d="M5 24q19-22 38 0-19 22-38 0z" fill="#fff" stroke={INK} strokeWidth="2.5" />
      <circle cx="24" cy="24" r="9" fill="#ffc93c" />
      <path d="M24 19a3.5 3.5 0 0 1 2 6.4l1.5 5.6h-7l1.5-5.6a3.5 3.5 0 0 1 2-6.4z" fill={INK} />
    </g>,
  ],
};

export function MoodArt({ mood, size = 44 }: { mood: string; size?: number }) {
  const [background, art] = ART[mood] ?? ART.funny;
  return (
    <svg aria-hidden viewBox="0 0 48 48" width={size} height={size} className="shrink-0">
      <rect width="48" height="48" rx="14" fill={background} />
      {art}
    </svg>
  );
}

/** Illustrated mood buttons. */
export function MoodGrid({
  moods,
  selected,
  isLocked,
  onPick,
  idle = "bg-surface",
}: {
  moods: MoodDefinition[];
  selected: string[];
  isLocked?: (mood: MoodDefinition) => boolean;
  onPick: (id: string) => void;
  idle?: string;
}) {
  return (
    <div className="grid grid-cols-3 gap-2 sm:grid-cols-4">
      {moods.map((m) => {
        const locked = isLocked?.(m) ?? false;
        const on = selected.includes(m.id) && !locked;
        return (
          <button
            key={m.id}
            type="button"
            disabled={locked}
            aria-pressed={on}
            title={m.tagline}
            onClick={() => onPick(m.id)}
            className={cx("tap flex flex-col items-center gap-1.5 rounded-3xl px-1 py-3 disabled:opacity-35", on ? "bg-raised ring-4 ring-brand" : idle)}
          >
            <MoodArt mood={m.id} />
            <span className="text-center text-xs font-extrabold leading-tight">{m.label}</span>
            <span className="line-clamp-2 px-0.5 text-center text-[10px] font-medium leading-tight text-soft">{m.tagline}</span>
          </button>
        );
      })}
    </div>
  );
}
