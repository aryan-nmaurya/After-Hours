"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowRight,
  Flame,
  Play,
  QrCode,
  RotateCcw,
  Sparkles,
  UsersRound,
  WifiOff,
} from "lucide-react";
import { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { GameEmblem, getGameArt } from "@/components/games/GameArtwork";
import { listOfflineGameDefinitions } from "@/features/games/registry";
import { apiFetch } from "@/lib/api";
import { GameDefinition, SavedGroup } from "@/lib/types";

interface HistorySummary {
  id: string;
  status: string;
  maturity_mode: string;
  locale: string;
  current_round_number: number;
  selected_games: string[];
  players: { id: string; display_name: string; score: number }[];
}

export default function HomePage() {
  const router = useRouter();
  const [roomCode, setRoomCode] = useState("");

  const { data: games } = useQuery({
    queryKey: ["games"],
    queryFn: () => apiFetch<GameDefinition[]>("/games/"),
    placeholderData: listOfflineGameDefinitions(),
  });

  const { data: groups } = useQuery({
    queryKey: ["groups"],
    queryFn: () => apiFetch<SavedGroup[]>("/groups/"),
  });

  const { data: history } = useQuery({
    queryKey: ["history"],
    queryFn: () => apiFetch<HistorySummary[]>("/history/"),
  });

  const activeSession = history?.find((s) => s.status === "ACTIVE" || s.status === "PAUSED");
  const lastCompleted = history?.find((s) => s.status === "COMPLETED");

  return (
    <AppShell>
      <div className="space-y-8">
        {/* Hero */}
        <section className="relative overflow-hidden rounded-3xl border border-[var(--border-subtle)] bg-gradient-to-br from-violet-950/60 via-[var(--bg-surface)] to-pink-950/40 p-6 sm:p-8">
          <div className="max-w-2xl space-y-4">
            <div className="inline-flex items-center gap-2 rounded-full border border-violet-400/30 bg-violet-500/15 px-3 py-1 text-xs font-medium text-violet-300">
              <Sparkles className="h-3.5 w-3.5" />
              <span>Relationship-Aware Social Party Platform</span>
            </div>
            <h1 className="font-[family-name:var(--font-display)] text-3xl sm:text-4xl lg:text-5xl font-bold tracking-tight">
              Turn every hangout into{" "}
              <span className="bg-gradient-to-r from-violet-400 via-pink-400 to-teal-300 bg-clip-text text-transparent">
                After Hours
              </span>
            </h1>
            <p className="text-sm sm:text-base text-[var(--text-secondary)] leading-relaxed">
              12 curated party games built for friends, couples, siblings, and mixed crowds. Smart
              eligibility, pass-the-phone privacy shields, and English decks.
            </p>
            <div className="flex flex-wrap gap-3 pt-1">
              <Link
                href="/setup"
                className="inline-flex items-center justify-center gap-2 min-h-[48px] px-6 rounded-2xl bg-gradient-to-r from-violet-600 to-pink-600 hover:from-violet-500 hover:to-pink-500 text-white font-semibold text-sm shadow-lg shadow-violet-600/25 transition-all"
              >
                <Flame className="h-4 w-4" />
                <span>Start New Game</span>
              </Link>
              <Link
                href="/offline"
                className="inline-flex items-center justify-center gap-2 min-h-[48px] px-5 rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] hover:border-teal-400/50 text-sm font-medium transition-colors"
              >
                <WifiOff className="h-4 w-4 text-teal-400" />
                <span>Offline Classic Mode</span>
              </Link>
            </div>
          </div>
        </section>

        {/* Resume / Play Again / Join Room Strip */}
        <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {activeSession ? (
            <Link
              href={`/play/${activeSession.id}`}
              className="group rounded-2xl border border-teal-500/40 bg-teal-500/10 p-5 flex flex-col justify-between gap-3 hover:border-teal-400 transition-colors"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-teal-300">
                  {activeSession.status === "PAUSED" ? "Paused Session" : "Live Session"}
                </span>
                <Play className="h-4 w-4 text-teal-300 group-hover:translate-x-0.5 transition-transform" />
              </div>
              <div>
                <p className="font-[family-name:var(--font-display)] font-semibold text-lg">
                  Resume Round {activeSession.current_round_number}
                </p>
                <p className="text-xs text-[var(--text-secondary)] mt-1">
                  {activeSession.players.map((p) => p.display_name).join(", ")}
                </p>
              </div>
            </Link>
          ) : (
            <Link
              href="/players"
              className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 flex flex-col justify-between gap-3 hover:border-violet-500/40 transition-colors"
            >
              <span className="text-xs font-semibold uppercase tracking-wider text-violet-300">
                Player Roster
              </span>
              <div>
                <p className="font-[family-name:var(--font-display)] font-semibold text-lg">
                  Profiles &amp; Relationships
                </p>
                <p className="text-xs text-[var(--text-secondary)] mt-1">
                  Set ages, comfort limits, and pair tags once—reuse forever.
                </p>
              </div>
            </Link>
          )}

          {lastCompleted ? (
            <Link
              href={`/setup?replay=${lastCompleted.id}`}
              className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 flex flex-col justify-between gap-3 hover:border-pink-500/40 transition-colors"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-pink-300">
                  Play Again
                </span>
                <RotateCcw className="h-4 w-4 text-pink-300" />
              </div>
              <div>
                <p className="font-[family-name:var(--font-display)] font-semibold text-lg">
                  Replay Last Crew
                </p>
                <p className="text-xs text-[var(--text-secondary)] mt-1">
                  {lastCompleted.players.map((p) => p.display_name).join(", ")}
                </p>
              </div>
            </Link>
          ) : (
            <Link
              href="/groups"
              className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 flex flex-col justify-between gap-3 hover:border-pink-500/40 transition-colors"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-pink-300">
                  Saved Groups
                </span>
                <UsersRound className="h-4 w-4 text-pink-300" />
              </div>
              <div>
                <p className="font-[family-name:var(--font-display)] font-semibold text-lg">
                  {groups && groups.length > 0 ? `${groups.length} Saved Crews` : "Create a Group"}
                </p>
                <p className="text-xs text-[var(--text-secondary)] mt-1">
                  Save your college squad, family, or couple defaults.
                </p>
              </div>
            </Link>
          )}

          {/* Join Multi-Device Room */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (roomCode.trim()) router.push(`/room/${roomCode.trim().toUpperCase()}`);
            }}
            className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 flex flex-col justify-between gap-3"
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-amber-300">
                Join Room
              </span>
              <QrCode className="h-4 w-4 text-amber-300" />
            </div>
            <div className="flex gap-2">
              <input
                type="text"
                value={roomCode}
                onChange={(e) => setRoomCode(e.target.value.toUpperCase())}
                placeholder="ROOM CODE"
                maxLength={8}
                aria-label="Room code"
                className="min-w-0 flex-1 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm uppercase tracking-widest min-h-[44px]"
              />
              <button
                type="submit"
                className="min-h-[44px] px-4 rounded-xl bg-amber-500 text-slate-950 font-semibold text-sm hover:bg-amber-400 transition-colors"
              >
                Join
              </button>
            </div>
          </form>
        </section>

        {/* Recent Groups */}
        {groups && groups.length > 0 && (
          <section className="space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="font-[family-name:var(--font-display)] text-xl font-bold">
                Quick Launch Groups
              </h2>
              <Link href="/groups" className="text-sm text-violet-400 hover:underline">
                Manage groups
              </Link>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {groups.slice(0, 3).map((g) => (
                <Link
                  key={g.id}
                  href={`/setup?group=${g.id}`}
                  className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-4 flex items-center justify-between hover:border-violet-500/40 transition-colors min-h-[68px]"
                >
                  <div>
                    <p className="font-semibold">{g.name}</p>
                    <p className="text-xs text-[var(--text-secondary)]">
                      {g.players.length} players
                    </p>
                  </div>
                  <ArrowRight className="h-4 w-4 text-violet-400" />
                </Link>
              ))}
            </div>
          </section>
        )}

        {/* 12 Core Games */}
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-[family-name:var(--font-display)] text-xl sm:text-2xl font-bold">
                12 Core Party Games
              </h2>
              <p className="text-xs sm:text-sm text-[var(--text-secondary)]">
                Play solo or mix any compatible subset into one seamless session.
              </p>
            </div>
            <Link
              href="/games"
              className="text-sm font-medium text-violet-400 hover:text-violet-300"
            >
              View all &rarr;
            </Link>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {(games || []).map((game) => {
              const art = getGameArt(game.slug);
              return (
                <Link
                  key={game.slug}
                  href={`/setup?game=${game.slug}`}
                  className="group rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 flex flex-col justify-between gap-4 hover:border-violet-500/50 transition-all"
                >
                  <div className="flex items-start gap-3.5">
                    <GameEmblem slug={game.slug} />
                    <div className="min-w-0">
                      <span
                        className={`inline-block text-[11px] font-medium px-2 py-0.5 rounded-full border mb-1.5 ${art.accent}`}
                      >
                        {art.badge}
                      </span>
                      <h3 className="font-[family-name:var(--font-display)] font-bold text-base leading-snug">
                        {game.name}
                      </h3>
                    </div>
                  </div>
                  <p className="text-xs sm:text-sm text-[var(--text-secondary)] line-clamp-2">
                    {game.tagline}
                  </p>
                  <div className="flex items-center justify-between text-xs text-[var(--text-secondary)] pt-1 border-t border-[var(--border-subtle)]">
                    <span>{game.min_players}+ players</span>
                    <span className="text-violet-400 font-medium group-hover:translate-x-0.5 transition-transform">
                      Play &rarr;
                    </span>
                  </div>
                </Link>
              );
            })}
          </div>
        </section>
      </div>
    </AppShell>
  );
}
