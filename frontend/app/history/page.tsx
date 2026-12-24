"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { Play, RotateCcw } from "lucide-react";
import { useRouter } from "next/navigation";
import { GameEmblem } from "@/components/games/GameArtwork";
import { AppShell } from "@/components/layout/AppShell";
import { Avatar, Button, ButtonLink, EmptyState, Notice, PageTitle, Skeleton } from "@/components/ui";
import { gameTheme } from "@/features/games/theme";
import { apiFetch } from "@/lib/api";
import { GameSessionSnapshot } from "@/lib/types";

interface HistoryItem {
  id: string;
  status: string;
  current_round_number: number;
  selected_games: string[];
  players: { id: string; display_name: string; score: number }[];
  updated_at: string;
}

const STATUS: Record<string, string> = { ACTIVE: "In progress", PAUSED: "Paused", COMPLETED: "Finished", ABANDONED: "Left early" };

export default function HistoryPage() {
  const router = useRouter();
  const { data: items = [], isLoading } = useQuery({ queryKey: ["history"], queryFn: () => apiFetch<HistoryItem[]>("/history/") });

  const replay = useMutation({
    mutationFn: async (id: string) => {
      const copy = await apiFetch<GameSessionSnapshot>(`/sessions/${id}/replay/`, { method: "POST" });
      return apiFetch<GameSessionSnapshot>(`/sessions/${copy.id}/start/`, { method: "POST" });
    },
    onSuccess: (session) => router.push(`/play?id=${session.id}`),
  });

  return (
    <AppShell>
      <div className="space-y-6">
        <PageTitle title="History" sub="Pick up where you left off. Private answers are never kept." />
        {replay.isError && <Notice>{(replay.error as Error).message}</Notice>}

        {isLoading ? (
          <Skeleton className="h-40" />
        ) : items.length === 0 ? (
          <EmptyState title="No nights yet">
            <ButtonLink href="/setup">Start your first game</ButtonLink>
          </EmptyState>
        ) : (
          <ul className="grid gap-4 md:grid-cols-2">
            {items.map((item) => {
              const open = item.status === "ACTIVE" || item.status === "PAUSED";
              const ranked = [...item.players].sort((a, b) => b.score - a.score);
              return (
                <li key={item.id} className="space-y-4 rounded-[2rem] bg-surface p-5">
                  <div className="flex items-center gap-3">
                    <div className="flex -space-x-3">
                      {item.selected_games.slice(0, 3).map((slug) => (
                        <GameEmblem key={slug} slug={slug} size="sm" />
                      ))}
                    </div>
                    <div className="min-w-0">
                      <h2 className="truncate text-xl font-extrabold">{item.selected_games.map((g) => gameTheme(g).name).join(", ") || "Party mix"}</h2>
                      <p className="text-sm text-soft">
                        {STATUS[item.status] ?? "Not started"} · {item.current_round_number} {item.current_round_number === 1 ? "round" : "rounds"} ·{" "}
                        {new Date(item.updated_at).toLocaleDateString(undefined, { day: "numeric", month: "short" })}
                      </p>
                    </div>
                  </div>
                  <ul className="flex flex-wrap gap-2">
                    {ranked.map((p) => (
                      <li key={p.id} className="flex items-center gap-2 rounded-full bg-raised py-1 pl-1 pr-3 text-sm font-bold">
                        <Avatar name={p.display_name} size={28} />
                        {p.display_name} <span className="tabular-nums text-soft">{p.score}</span>
                      </li>
                    ))}
                  </ul>
                  <div className="flex gap-2">
                    {open && (
                      <ButtonLink href={`/play?id=${item.id}`} className="flex-1">
                        <Play className="h-4 w-4 fill-current" aria-hidden /> Resume
                      </ButtonLink>
                    )}
                    <Button variant="secondary" className="flex-1" disabled={replay.isPending} onClick={() => replay.mutate(item.id)}>
                      <RotateCcw className="h-4 w-4" aria-hidden /> Play again
                    </Button>
                  </div>
                </li>
              );
            })}
          </ul>
        )}
      </div>
    </AppShell>
  );
}
