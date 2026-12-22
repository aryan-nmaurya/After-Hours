"use client";

import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Play, Trash2, UsersRound } from "lucide-react";
import { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { apiFetch } from "@/lib/api";
import { PlayerProfile, SavedGroup } from "@/lib/types";

export default function GroupsPage() {
  const qc = useQueryClient();
  const [name, setName] = useState("");
  const [selectedIds, setSelectedIds] = useState<string[]>([]);

  const { data: players = [] } = useQuery({
    queryKey: ["players"],
    queryFn: () => apiFetch<PlayerProfile[]>("/players/"),
  });

  const { data: groups = [] } = useQuery({
    queryKey: ["groups"],
    queryFn: () => apiFetch<SavedGroup[]>("/groups/"),
  });

  const createGroup = useMutation({
    mutationFn: () =>
      apiFetch<SavedGroup>("/groups/", {
        method: "POST",
        body: JSON.stringify({
          name: name.trim(),
          player_ids: selectedIds,
          default_config: { maturity_mode: "normal", locale: "en" },
        }),
      }),
    onSuccess: () => {
      setName("");
      setSelectedIds([]);
      qc.invalidateQueries({ queryKey: ["groups"] });
    },
  });

  const deleteGroup = useMutation({
    mutationFn: (id: string) => apiFetch(`/groups/${id}/`, { method: "DELETE" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["groups"] }),
  });

  const togglePlayer = (id: string) =>
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));

  return (
    <AppShell>
      <div className="space-y-8">
        <div>
          <h1 className="font-[family-name:var(--font-display)] text-2xl sm:text-3xl font-bold">
            Saved Groups
          </h1>
          <p className="text-sm text-[var(--text-secondary)] mt-1">
            Bundle recurring squads with saved defaults for instant 1-tap starts.
          </p>
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (name.trim() && selectedIds.length >= 2) createGroup.mutate();
          }}
          className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 space-y-4"
        >
          <h2 className="font-[family-name:var(--font-display)] font-bold text-lg flex items-center gap-2">
            <UsersRound className="h-5 w-5 text-violet-400" />
            Create Group
          </h2>
          <input
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Group name (e.g. Hostel Roomies, Sunday Family)"
            className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-sm min-h-[44px]"
          />

          <div className="space-y-2">
            <p className="text-xs text-[var(--text-secondary)]">Select at least 2 players:</p>
            <div className="flex flex-wrap gap-2">
              {players.map((p) => {
                const active = selectedIds.includes(p.id);
                return (
                  <button
                    key={p.id}
                    type="button"
                    onClick={() => togglePlayer(p.id)}
                    className={`min-h-[44px] px-4 rounded-xl text-sm font-medium border transition-colors ${
                      active
                        ? "bg-violet-600/25 border-violet-400 text-violet-200"
                        : "bg-[var(--bg-elevated)] border-[var(--border-subtle)] text-[var(--text-secondary)]"
                    }`}
                  >
                    {p.display_name}
                  </button>
                );
              })}
            </div>
          </div>

          <button
            type="submit"
            disabled={!name.trim() || selectedIds.length < 2 || createGroup.isPending}
            className="min-h-[44px] px-6 rounded-xl bg-violet-600 hover:bg-violet-500 disabled:opacity-40 text-white font-semibold text-sm"
          >
            Save Group
          </button>
        </form>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {groups.map((g) => (
            <div
              key={g.id}
              className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 flex flex-col justify-between gap-4"
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <h3 className="font-[family-name:var(--font-display)] font-bold text-lg">
                    {g.name}
                  </h3>
                  <p className="text-xs text-[var(--text-secondary)] mt-1">
                    {g.players.map((p) => p.display_name).join(" · ")}
                  </p>
                </div>
                <button
                  type="button"
                  aria-label={`Delete ${g.name}`}
                  onClick={() => deleteGroup.mutate(g.id)}
                  className="min-h-[44px] min-w-[44px] flex items-center justify-center rounded-xl text-[var(--text-secondary)] hover:text-rose-400"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
              <Link
                href={`/setup?group=${g.id}`}
                className="inline-flex items-center justify-center gap-2 min-h-[44px] rounded-xl bg-gradient-to-r from-violet-600 to-pink-600 text-white font-semibold text-sm"
              >
                <Play className="h-4 w-4" />
                Launch Session with {g.name}
              </Link>
            </div>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
