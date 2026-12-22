"use client";

import Link from "next/link";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Play, RotateCcw, Trophy } from "lucide-react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/AppShell";
import { apiFetch } from "@/lib/api";
import { GameSessionSnapshot } from "@/lib/types";

interface HistoryItem {
  id: string;
  status: string;
  maturity_mode: string;
  locale: string;
  rotation_mode: string;
  current_round_number: number;
  selected_games: string[];
  players: { id: string; display_name: string; score: number }[];
  updated_at: string;
}

export default function HistoryPage() {
  const router = useRouter();
  const { data: items = [], isLoading } = useQuery({
    queryKey: ["history"],
    queryFn: () => apiFetch<HistoryItem[]>("/history/"),
  });

  const replayMutation = useMutation({
    mutationFn: async (sessionId: string) => {
      const cloned = await apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/replay/`, {
        method: "POST",
      });
      return apiFetch<GameSessionSnapshot>(`/sessions/${cloned.id}/start/`, {
        method: "POST",
      });
    },
    onSuccess: (started) => router.push(`/play/${started.id}`),
  });

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="font-[family-name:var(--font-display)] text-2xl sm:text-3xl font-bold">
            Session History
          </h1>
          <p className="text-sm text-[var(--text-secondary)] mt-1">
            Resume paused games or replay a past crew without overwriting records. Private answers
            are never retained.
          </p>
        </div>

        {isLoading ? (
          <div className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-6 text-sm text-[var(--text-secondary)]">
            Loading sessions...
          </div>
        ) : items.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-[var(--border-subtle)] p-10 text-center space-y-3">
            <p className="text-sm text-[var(--text-secondary)]">No sessions recorded yet.</p>
            <Link
              href="/setup"
              className="inline-flex items-center justify-center min-h-[44px] px-5 rounded-xl bg-violet-600 text-white text-sm font-semibold"
            >
              Start Your First Session
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {items.map((item) => (
              <div
                key={item.id}
                className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 flex flex-col justify-between gap-4"
              >
                <div className="space-y-2">
                  <div className="flex items-center justify-between text-xs">
                    <span className="px-2.5 py-1 rounded-full bg-violet-500/15 text-violet-300 font-semibold">
                      {item.status}
                    </span>
                    <span className="text-[var(--text-secondary)]">
                      {item.current_round_number} rounds · {item.maturity_mode.toUpperCase()}
                    </span>
                  </div>
                  <p className="font-[family-name:var(--font-display)] font-bold">
                    {item.selected_games.join(" · ") || "Party Mix"}
                  </p>
                  <div className="flex flex-wrap gap-2 pt-1">
                    {item.players.map((p, idx) => (
                      <span
                        key={p.id}
                        className="inline-flex items-center gap-1 rounded-lg bg-[var(--bg-elevated)] px-2.5 py-1 text-xs"
                      >
                        {idx === 0 && item.status === "COMPLETED" && (
                          <Trophy className="h-3 w-3 text-amber-400" />
                        )}
                        {p.display_name}: {p.score}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="flex gap-2">
                  {(item.status === "ACTIVE" || item.status === "PAUSED") && (
                    <Link
                      href={`/play/${item.id}`}
                      className="flex-1 min-h-[44px] rounded-xl bg-teal-600 hover:bg-teal-500 text-white text-sm font-semibold flex items-center justify-center gap-1.5"
                    >
                      <Play className="h-4 w-4" />
                      Resume
                    </Link>
                  )}
                  <button
                    type="button"
                    disabled={replayMutation.isPending}
                    onClick={() => replayMutation.mutate(item.id)}
                    className="flex-1 min-h-[44px] rounded-xl bg-[var(--bg-elevated)] hover:bg-violet-600 hover:text-white text-sm font-semibold flex items-center justify-center gap-1.5 transition-colors"
                  >
                    <RotateCcw className="h-4 w-4" />
                    Replay Crew
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
