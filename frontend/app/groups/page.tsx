"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Play, Trash2 } from "lucide-react";
import { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { Avatar, Button, ButtonLink, Chip, EmptyState, IconButton, Notice, PageTitle, Sheet, Skeleton, fieldClass } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { PlayerProfile, SavedGroup } from "@/lib/types";

export default function GroupsPage() {
  const qc = useQueryClient();
  const [name, setName] = useState("");
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [removing, setRemoving] = useState<SavedGroup | null>(null);

  const { data: players = [] } = useQuery({ queryKey: ["players"], queryFn: () => apiFetch<PlayerProfile[]>("/players/") });
  const { data: groups = [], isLoading } = useQuery({ queryKey: ["groups"], queryFn: () => apiFetch<SavedGroup[]>("/groups/") });

  const createGroup = useMutation({
    mutationFn: () =>
      apiFetch<SavedGroup>("/groups/", {
        method: "POST",
        body: JSON.stringify({ name: name.trim(), player_ids: selectedIds, default_config: { maturity_mode: "normal" } }),
      }),
    onSuccess: () => {
      setName("");
      setSelectedIds([]);
      qc.invalidateQueries({ queryKey: ["groups"] });
    },
  });
  const deleteGroup = useMutation({
    mutationFn: (id: string) => apiFetch(`/groups/${id}/`, { method: "DELETE" }),
    onSuccess: () => {
      setRemoving(null);
      qc.invalidateQueries({ queryKey: ["groups"] });
    },
  });

  const toggle = (id: string) => setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  const error = createGroup.error || deleteGroup.error;

  return (
    <AppShell>
      <div className="space-y-6">
        <PageTitle title="Groups" sub="Your regular crews, one tap from playing." />
        {error && <Notice>{(error as Error).message}</Notice>}

        {isLoading ? (
          <Skeleton className="h-40" />
        ) : groups.length === 0 ? (
          <EmptyState title="No groups yet">Pick two or more players below and name the crew.</EmptyState>
        ) : (
          <ul className="grid gap-4 md:grid-cols-2">
            {groups.map((g) => (
              <li key={g.id} className="space-y-4 rounded-[2rem] bg-surface p-5">
                <div className="flex items-start gap-3">
                  <div className="min-w-0 flex-1">
                    <h2 className="truncate text-2xl font-extrabold">{g.name}</h2>
                    <p className="truncate text-sm text-soft">{g.players.map((p) => p.display_name).join(", ")}</p>
                  </div>
                  <IconButton variant="ghost" label={`Delete ${g.name}`} onClick={() => setRemoving(g)}>
                    <Trash2 className="h-4 w-4" />
                  </IconButton>
                </div>
                <div className="flex -space-x-3">
                  {g.players.slice(0, 8).map((p) => (
                    <Avatar key={p.id} name={p.display_name} size={44} className="ring-4 ring-surface" />
                  ))}
                </div>
                <ButtonLink href={`/setup?group=${g.id}`} className="w-full">
                  <Play className="h-4 w-4 fill-current" aria-hidden /> Play
                </ButtonLink>
              </li>
            ))}
          </ul>
        )}

        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (name.trim() && selectedIds.length >= 2) createGroup.mutate();
          }}
          className="space-y-3 rounded-3xl bg-surface p-5"
        >
          <h2 className="text-2xl font-bold">New group</h2>
          <input required aria-label="Group name" value={name} onChange={(e) => setName(e.target.value)} placeholder="Group name, e.g. Sunday Family" className={fieldClass} />
          {players.length === 0 ? (
            <ButtonLink href="/players" variant="secondary">
              Add players first
            </ButtonLink>
          ) : (
            <div className="flex flex-wrap gap-2">
              {players.map((p) => (
                <Chip key={p.id} selected={selectedIds.includes(p.id)} onClick={() => toggle(p.id)} className="!pl-1">
                  <Avatar name={p.display_name} size={32} />
                  {p.display_name}
                </Chip>
              ))}
            </div>
          )}
          <Button type="submit" size="lg" className="w-full" disabled={!name.trim() || selectedIds.length < 2 || createGroup.isPending}>
            Save Group
          </Button>
        </form>
      </div>

      <Sheet open={removing !== null} onClose={() => setRemoving(null)} title={`Delete ${removing?.name ?? ""}?`}>
        <p className="mb-4 text-soft">The players themselves stay.</p>
        <div className="grid gap-2">
          <Button variant="danger" disabled={deleteGroup.isPending} onClick={() => removing && deleteGroup.mutate(removing.id)}>
            Delete group
          </Button>
          <Button variant="secondary" onClick={() => setRemoving(null)}>
            Keep
          </Button>
        </div>
      </Sheet>
    </AppShell>
  );
}
