"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { Avatar, fieldClass } from "@/components/ui";
import { fieldStyle, gameTheme } from "@/features/games/theme";
import { apiFetch } from "@/lib/api";
import { GameSessionSnapshot } from "@/lib/types";

export default function TVDisplayPage() {
  const { code } = useParams<{ code: string }>();
  const [session, setSession] = useState<GameSessionSnapshot | null>(null);
  const [displayToken, setDisplayToken] = useState("");
  const [authorized, setAuthorized] = useState(false);

  // The host's "TV screen link" carries the token after '#', which never reaches a server log.
  useEffect(() => {
    const fromLink = window.location.hash.slice(1);
    if (fromLink) setDisplayToken(fromLink);
  }, []);

  useEffect(() => {
    const load = () => {
      const headers: Record<string, string> = displayToken
        ? { "X-Room-Display-Token": displayToken }
        : {};
      apiFetch<{ session: GameSessionSnapshot }>(`/rooms/${code}/?display=1`, { headers })
        .then((d) => {
          setSession(d.session);
          setAuthorized(true);
        })
        .catch(() => setAuthorized(false));
    };
    load();
    const timer = setInterval(load, 2500);
    return () => clearInterval(timer);
  }, [code, displayToken]);

  if (!authorized && !session) {
    return (
      <div className="flex min-h-dvh items-center justify-center p-6">
        <div className="w-full max-w-md space-y-4 text-center">
          <h1 className="text-4xl font-extrabold">TV screen · {code}</h1>
          <p className="text-soft">Open the TV screen link from the host&apos;s room panel, or paste its code.</p>
          <input type="password" aria-label="TV screen code" value={displayToken} onChange={(e) => setDisplayToken(e.target.value)} placeholder="TV screen code" className={fieldClass} />
        </div>
      </div>
    );
  }

  if (!session || !session.current_round) {
    return (
      <div className="flex min-h-dvh items-center justify-center p-8 text-center">
        <p className="text-3xl font-bold">Waiting for room {code}…</p>
      </div>
    );
  }

  const round = session.current_round;
  const theme = gameTheme(round.game_slug);
  const promptText =
    (round.rendered_payload?.prompt_text as string) ||
    ((round.public_state?.prompt as Record<string, unknown>)?.prompt_text as string) ||
    "Get ready for the next card…";
  const options = (round.rendered_payload?.options as string[]) || [];
  const active = session.players.find((p) => p.id === round.active_player_id);

  return (
    <div className="field flex min-h-dvh flex-col items-center justify-between gap-8 p-8 text-center lg:p-14" style={fieldStyle(round.game_slug)}>
      <header>
        <h1 className="text-4xl font-extrabold">{theme.name}</h1>
        <p className="text-xl font-bold opacity-85">
          Room {code} · Round {round.round_number}
          {active ? ` · ${active.display_name}'s turn` : ""}
        </p>
      </header>
      <div className="max-w-5xl space-y-8">
        <p className="text-4xl font-extrabold leading-tight [font-family:var(--font-display)] lg:text-7xl">{promptText}</p>
        {options.length > 0 && (
          <div className="flex flex-wrap justify-center gap-4">
            {options.map((o) => (
              <span key={o} className="paper rounded-3xl px-8 py-4 text-2xl font-extrabold lg:text-4xl">
                {o}
              </span>
            ))}
          </div>
        )}
      </div>
      <ul className="flex flex-wrap justify-center gap-6">
        {session.players.map((p) => (
          <li key={p.id} className="flex flex-col items-center gap-1">
            <Avatar name={p.display_name} size={64} />
            <span className="font-bold">{p.display_name}</span>
            <span className="text-2xl font-extrabold tabular-nums">{p.score}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
