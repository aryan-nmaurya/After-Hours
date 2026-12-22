"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { GameEmblem } from "@/components/games/GameArtwork";
import { apiFetch } from "@/lib/api";
import { GameSessionSnapshot } from "@/lib/types";

export default function TVDisplayPage() {
  const { code } = useParams<{ code: string }>();
  const [session, setSession] = useState<GameSessionSnapshot | null>(null);
  const [displayToken, setDisplayToken] = useState("");
  const [authorized, setAuthorized] = useState(false);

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
      <div className="min-h-dvh flex items-center justify-center p-6">
        <div className="w-full max-w-md rounded-3xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-6 space-y-4">
          <h1 className="font-[family-name:var(--font-display)] text-xl font-bold">
            TV Display · Room {code}
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">
            Enter the Host Display Token (or view from the host browser) to authorize this screen.
          </p>
          <input
            type="password"
            value={displayToken}
            onChange={(e) => setDisplayToken(e.target.value)}
            placeholder="Host Display Token"
            className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-sm min-h-[44px]"
          />
        </div>
      </div>
    );
  }

  if (!session || !session.current_round) {
    return (
      <div className="min-h-dvh flex items-center justify-center p-8 text-center">
        <p className="text-xl text-[var(--text-secondary)]">
          Waiting for After Hours Room {code}...
        </p>
      </div>
    );
  }

  const round = session.current_round;
  const promptText =
    (round.rendered_payload?.prompt_text as string) ||
    ((round.public_state?.prompt as Record<string, unknown>)?.prompt_text as string) ||
    "Get ready for the next card...";

  return (
    <div className="min-h-dvh flex flex-col justify-between p-8 lg:p-14 bg-[var(--bg-canvas)]">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <GameEmblem slug={round.game_slug} size="lg" />
          <div>
            <p className="text-sm uppercase tracking-widest text-violet-300">
              After Hours · Room {code}
            </p>
            <h1 className="font-[family-name:var(--font-display)] text-2xl font-bold capitalize">
              {round.game_slug.replaceAll("_", " ")} · Round {round.round_number}
            </h1>
          </div>
        </div>
      </div>

      <div className="my-auto rounded-3xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-10 lg:p-16 text-center">
        <p className="font-[family-name:var(--font-display)] text-3xl lg:text-5xl font-bold leading-tight">
          {promptText}
        </p>
      </div>

      <div className="flex flex-wrap justify-center gap-4">
        {session.players.map((p) => (
          <div
            key={p.id}
            className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-5 py-3 text-sm font-semibold"
          >
            {p.display_name}: <span className="text-teal-300">{p.score}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
