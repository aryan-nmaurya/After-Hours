"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Play, RotateCcw, Smartphone, UsersRound, Wifi, WifiOff } from "lucide-react";
import { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { Avatar, Button, Notice, cx, fieldClass } from "@/components/ui";
import { fieldStyle, gameTheme } from "@/features/games/theme";
import { listOfflineGameDefinitions } from "@/features/games/registry";
import { apiFetch } from "@/lib/api";
import { NATIVE } from "@/lib/platform";
import { GameDefinition, GameSessionSnapshot, SavedGroup } from "@/lib/types";

interface HistorySummary {
  id: string;
  status: string;
  current_round_number: number;
  players: { id: string; display_name: string; score: number }[];
}

export default function HomePage() {
  const router = useRouter();
  const [roomCode, setRoomCode] = useState("");

  const { data: games = [] } = useQuery({
    queryKey: ["games"],
    queryFn: () => apiFetch<GameDefinition[]>("/games/"),
    placeholderData: listOfflineGameDefinitions(),
  });
  const { data: groups = [] } = useQuery({ queryKey: ["groups"], queryFn: () => apiFetch<SavedGroup[]>("/groups/") });
  const { data: history = [] } = useQuery({ queryKey: ["history"], queryFn: () => apiFetch<HistorySummary[]>("/history/") });

  const active = history.find((s) => s.status === "ACTIVE" || s.status === "PAUSED");
  const last = history.find((s) => s.status === "COMPLETED");

  // Same players and games again, dealt straight into round one.
  const replay = useMutation({
    mutationFn: async (id: string) => {
      const copy = await apiFetch<GameSessionSnapshot>(`/sessions/${id}/replay/`, { method: "POST" });
      return apiFetch<GameSessionSnapshot>(`/sessions/${copy.id}/start/`, { method: "POST" });
    },
    onSuccess: (session) => router.push(`/play?id=${session.id}`),
  });

  const names = (s: HistorySummary) => s.players.map((p) => p.display_name).join(", ");

  return (
    <AppShell>
      <div className="space-y-8">
        <section className="space-y-4">
          <h1 className="text-5xl font-extrabold leading-[0.95] tracking-tight sm:text-7xl">
            After Hours
            <span className="block text-brand">starts now.</span>
          </h1>
          <p className="max-w-md text-lg text-soft">
            Pick how you want to play: pass one phone around, or let everyone join on their own phone.
          </p>
          <div className="grid gap-3 sm:grid-cols-2">
            <Link
              href="/setup"
              className="lip flex items-center gap-3.5 rounded-3xl bg-brand p-4 text-onbrand"
            >
              <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-black/15">
                <Smartphone className="h-6 w-6" aria-hidden />
              </span>
              <span className="min-w-0 flex-1">
                <span className="block text-xl font-extrabold leading-tight [font-family:var(--font-display)]">
                  Single Phone
                </span>
                <span className="block text-xs font-bold opacity-90">Pass &amp; play · Works offline</span>
              </span>
              <Play className="h-5 w-5 shrink-0 fill-current" aria-hidden />
            </Link>
            <Link
              href="/multiplayer"
              className="lip flex items-center gap-3.5 rounded-3xl bg-raised p-4 text-ink"
            >
              <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-ok text-bg">
                <Wifi className="h-6 w-6" aria-hidden />
              </span>
              <span className="min-w-0 flex-1">
                <span className="block text-xl font-extrabold leading-tight [font-family:var(--font-display)]">
                  Multi Phone
                </span>
                <span className="block text-xs font-bold text-soft">Same Wi-Fi or hotspot · No internet</span>
              </span>
            </Link>
          </div>
        </section>

        {(active || last) && (
          <section className="grid gap-3 sm:grid-cols-2">
            {active && (
              <Link href={`/play?id=${active.id}`} className="lip flex items-center gap-3 rounded-3xl bg-raised p-4">
                <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-ok text-bg">
                  <Play className="h-6 w-6 fill-current" aria-hidden />
                </span>
                <span className="min-w-0">
                  <span className="block font-extrabold">Resume round {active.current_round_number}</span>
                  <span className="block truncate text-sm text-soft">{names(active)}</span>
                </span>
              </Link>
            )}
            {last && (
              <button type="button" disabled={replay.isPending} onClick={() => replay.mutate(last.id)} className="lip flex items-center gap-3 rounded-3xl bg-raised p-4 text-left disabled:opacity-60">
                <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-sun text-bg">
                  <RotateCcw className="h-6 w-6" aria-hidden />
                </span>
                <span className="min-w-0">
                  <span className="block font-extrabold">{replay.isPending ? "Dealing…" : "Same crew again"}</span>
                  <span className="block truncate text-sm text-soft">{names(last)}</span>
                </span>
              </button>
            )}
          </section>
        )}
        {replay.isError && <Notice>{(replay.error as Error).message}</Notice>}

        {groups.length > 0 && (
          <section className="space-y-3">
            <h2 className="text-2xl font-bold">Your groups</h2>
            <div className="-mx-4 flex gap-3 overflow-x-auto px-4 pb-2 [scrollbar-width:none]">
              {groups.map((g) => (
                <Link key={g.id} href={`/setup?group=${g.id}`} className="lip w-40 shrink-0 rounded-3xl bg-surface p-4">
                  <span className="flex -space-x-2">
                    {g.players.slice(0, 4).map((p) => (
                      <Avatar key={p.id} name={p.display_name} size={32} className="ring-2 ring-surface" />
                    ))}
                  </span>
                  <span className="mt-3 line-clamp-2 break-words font-extrabold leading-tight">{g.name}</span>
                  <span className="text-xs text-soft">{g.players.length} players</span>
                </Link>
              ))}
            </div>
          </section>
        )}

        <section className="space-y-3">
          <h2 className="text-2xl font-bold">Pick a game</h2>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
            {games.map((g) => {
              const theme = gameTheme(g.slug);
              const Icon = theme.icon;
              return (
                <Link key={g.slug} href={`/setup?game=${g.slug}`} className="lip field relative flex min-h-36 flex-col justify-end overflow-hidden rounded-3xl p-4" style={fieldStyle(g.slug)}>
                  <Icon aria-hidden className="absolute -right-3 -top-3 h-24 w-24 rotate-12 opacity-25" />
                  <span className="text-lg font-extrabold leading-tight [font-family:var(--font-display)]">{g.name}</span>
                  <span className="text-xs font-semibold opacity-90">{theme.hook}</span>
                </Link>
              );
            })}
          </div>
        </section>

        <section className="grid gap-3 sm:grid-cols-2">
          {!NATIVE && (
<form
            className="rounded-3xl bg-surface p-4"
            onSubmit={(e) => {
              e.preventDefault();
              if (roomCode.trim()) router.push(`/room/${roomCode.trim().toUpperCase()}`);
            }}
          >
            <label htmlFor="room-code" className="font-extrabold">
              Join a friend&apos;s room
            </label>
            <div className="mt-2 flex gap-2">
              <input id="room-code" value={roomCode} onChange={(e) => setRoomCode(e.target.value.toUpperCase())} placeholder="CODE" autoCapitalize="characters" autoComplete="off" maxLength={8} className={cx(fieldClass, "min-w-0 font-extrabold uppercase tracking-[0.3em]")} />
              <Button type="submit" variant="secondary" disabled={!roomCode.trim()}>
                Join
              </Button>
            </div>
          </form>
)}
          {!NATIVE && (
<Link href="/offline" className="lip flex items-center gap-3 rounded-3xl bg-surface p-4">
            <WifiOff className="h-7 w-7 text-ok" aria-hidden />
            <span>
              <span className="block font-extrabold">No internet?</span>
              <span className="text-sm text-soft">Play pass-the-phone offline</span>
            </span>
          </Link>
)}
          {groups.length === 0 && (
            <Link href="/groups" className="lip flex items-center gap-3 rounded-3xl bg-surface p-4">
              <UsersRound className="h-7 w-7 text-brand" aria-hidden />
              <span>
                <span className="block font-extrabold">Save your crew</span>
                <span className="text-sm text-soft">Start in one tap next time</span>
              </span>
            </Link>
          )}
        </section>
      </div>
    </AppShell>
  );
}
