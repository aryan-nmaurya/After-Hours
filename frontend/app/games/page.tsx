"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { CheckCircle2, Smartphone, Users, WifiOff } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { GameEmblem, getGameArt } from "@/components/games/GameArtwork";
import { listOfflineGameDefinitions } from "@/features/games/registry";
import { apiFetch } from "@/lib/api";
import { GameDefinition } from "@/lib/types";

export default function GamesLibraryPage() {
  const { data: games } = useQuery({
    queryKey: ["games"],
    queryFn: () => apiFetch<GameDefinition[]>("/games/"),
    placeholderData: listOfflineGameDefinitions(),
  });

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
          <div>
            <h1 className="font-[family-name:var(--font-display)] text-2xl sm:text-3xl font-bold">
              Game Library
            </h1>
            <p className="text-sm text-[var(--text-secondary)] mt-1">
              All 12 initial After Hours games—playable individually or mixed together.
            </p>
          </div>
          <Link
            href="/setup"
            className="inline-flex items-center justify-center min-h-[44px] px-5 rounded-xl bg-violet-600 hover:bg-violet-500 text-white text-sm font-semibold"
          >
            Build Mixed Session
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {(games || []).map((game) => {
            const art = getGameArt(game.slug);
            const counts = game.approved_counts;
            return (
              <div
                key={game.slug}
                className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 flex flex-col justify-between gap-4"
              >
                <div className="space-y-3">
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-center gap-3.5">
                      <GameEmblem slug={game.slug} size="lg" />
                      <div>
                        <span
                          className={`inline-block text-[11px] font-medium px-2 py-0.5 rounded-full border mb-1 ${art.accent}`}
                        >
                          {art.badge}
                        </span>
                        <h2 className="font-[family-name:var(--font-display)] text-lg font-bold">
                          {game.name}
                        </h2>
                      </div>
                    </div>
                  </div>
                  <p className="text-sm text-[var(--text-secondary)]">{game.description}</p>
                </div>

                <div className="space-y-3 pt-3 border-t border-[var(--border-subtle)]">
                  <div className="flex flex-wrap gap-2 text-xs text-[var(--text-secondary)]">
                    <span className="inline-flex items-center gap-1 rounded-lg bg-[var(--bg-elevated)] px-2.5 py-1">
                      <Users className="h-3.5 w-3.5" />
                      {game.min_players}–{game.max_players} players
                    </span>
                    {game.supports_pass_and_play && (
                      <span className="inline-flex items-center gap-1 rounded-lg bg-[var(--bg-elevated)] px-2.5 py-1">
                        <Smartphone className="h-3.5 w-3.5" />
                        Pass-the-phone
                      </span>
                    )}
                    {game.supports_offline && (
                      <span className="inline-flex items-center gap-1 rounded-lg bg-[var(--bg-elevated)] px-2.5 py-1 text-teal-300">
                        <WifiOff className="h-3.5 w-3.5" />
                        Offline ready
                      </span>
                    )}
                  </div>

                  {counts && (
                    <div className="flex items-center gap-3 text-xs text-[var(--text-secondary)]">
                      <CheckCircle2 className="h-3.5 w-3.5 text-teal-400 shrink-0" />
                      <span>
                        Approved pool: Normal {counts.normal} · Teen {counts.teen} · Adult{" "}
                        {counts.adult}
                      </span>
                    </div>
                  )}

                  <Link
                    href={`/setup?game=${game.slug}`}
                    className="w-full inline-flex items-center justify-center min-h-[44px] rounded-xl bg-[var(--bg-elevated)] hover:bg-violet-600 hover:text-white font-semibold text-sm transition-colors"
                  >
                    Play {game.name}
                  </Link>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AppShell>
  );
}
