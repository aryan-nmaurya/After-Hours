"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Pencil, Trash2 } from "lucide-react";
import { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { Avatar, Button, EmptyState, IconButton, Notice, PageTitle, Sheet, Skeleton, cx, fieldClass } from "@/components/ui";
import { RelationshipPicker, labelFrom, pairKey, type Connection } from "@/components/RelationshipPicker";
import { apiFetch } from "@/lib/api";
import { PlayerProfile, PlayerRelationship } from "@/lib/types";

export default function PlayersPage() {
  const qc = useQueryClient();
  const [name, setName] = useState("");
  const [age, setAge] = useState("");
  const [adultVerified, setAdultVerified] = useState(false);
  const [maxIntensity, setMaxIntensity] = useState(5);
  const [allowPhysicalContact, setAllowPhysicalContact] = useState(true);
  const [excludedTopics, setExcludedTopics] = useState("");
  const [removing, setRemoving] = useState<PlayerProfile | null>(null);
  const [editing, setEditing] = useState<PlayerProfile | null>(null);

  const { data: players = [], isLoading } = useQuery({
    queryKey: ["players"],
    queryFn: () => apiFetch<PlayerProfile[]>("/players/"),
  });
  const { data: relationships = [] } = useQuery({
    queryKey: ["relationships"],
    queryFn: () => apiFetch<PlayerRelationship[]>("/relationships/"),
  });

  const createPlayer = useMutation({
    mutationFn: () =>
      apiFetch<PlayerProfile>("/players/", {
        method: "POST",
        body: JSON.stringify({
          display_name: name.trim(),
          age: age ? Number(age) : null,
          adult_verified: adultVerified,
          comfort_boundaries: {
            max_intensity: maxIntensity,
            allow_physical_contact: allowPhysicalContact,
            excluded_topics: excludedTopics
              .split(",")
              .map((t) => t.trim().toLowerCase())
              .filter(Boolean),
          },
        }),
      }),
    onSuccess: () => {
      setName("");
      setAge("");
      setAdultVerified(false);
      setAllowPhysicalContact(true);
      setExcludedTopics("");
      qc.invalidateQueries({ queryKey: ["players"] });
    },
  });

  const archivePlayer = useMutation({
    mutationFn: (id: string) => apiFetch(`/players/${id}/`, { method: "PATCH", body: JSON.stringify({ is_archived: true }) }),
    onSuccess: () => {
      setRemoving(null);
      qc.invalidateQueries({ queryKey: ["players"] });
    },
  });

  const reload = () => qc.invalidateQueries({ queryKey: ["relationships"] });
  const saveRelationship = useMutation({
    mutationFn: (c: Connection) =>
      apiFetch("/relationships/bulk/", {
        method: "POST",
        body: JSON.stringify({ relationships: [{ player_a: c.a, player_b: c.b, label_a_to_b: c.label, confirmation_state: "confirmed" }] }),
      }),
    onSuccess: reload,
  });
  const forgetRelationship = useMutation({
    mutationFn: (id: string) => apiFetch(`/relationships/${id}/`, { method: "DELETE" }),
    onSuccess: reload,
  });

  const canVerifyAdult = age !== "" && Number(age) >= 18;
  const error = createPlayer.error || archivePlayer.error || saveRelationship.error || forgetRelationship.error;
  const saveEdit = useMutation({
    mutationFn: (p: PlayerProfile) =>
      apiFetch<PlayerProfile>(`/players/${p.id}/`, {
        method: "PATCH",
        body: JSON.stringify({
          display_name: p.display_name.trim(),
          age: p.age,
          adult_verified: p.age !== null && p.age >= 18 && p.adult_verified,
          comfort_boundaries: p.comfort_boundaries,
        }),
      }),
    onSuccess: () => {
      setEditing(null);
      qc.invalidateQueries({ queryKey: ["players"] });
    },
  });
  const present = new Set(players.map((p) => p.id));
  const known = relationships.filter((r) => present.has(r.player_a) && present.has(r.player_b));
  const rowFor = (a: string, b: string) => known.find((r) => pairKey(r.player_a, r.player_b) === pairKey(a, b));
  const asConnection = (r: PlayerRelationship): Connection => ({ a: r.player_a, b: r.player_b, label: r.label_a_to_b });

  return (
    <AppShell>
      <div className="space-y-6">
        <PageTitle title="Players" sub="Add your people once. They are ready every night after." />
        {error && <Notice>{(error as Error).message}</Notice>}

        {isLoading ? (
          <Skeleton className="h-28" />
        ) : players.length === 0 ? (
          <EmptyState title="Nobody here yet">Add the first player below.</EmptyState>
        ) : (
          <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {players.map((p) => (
              <li key={p.id} className="flex items-center gap-3 rounded-3xl bg-surface p-3">
                <Avatar name={p.display_name} size={52} />
                <span className="min-w-0 flex-1">
                  <span data-testid="player-card-name" className="block break-words text-lg font-extrabold leading-tight">
                    {p.display_name}
                  </span>
                  <span className="text-sm text-soft">
                    <span className="capitalize">{p.age_band === "unknown" ? "Age not set" : p.age_band}</span>
                    {p.adult_verified ? " · 18+ confirmed" : ""}
                  </span>
                </span>
                <IconButton variant="ghost" label={`Edit ${p.display_name}`} onClick={() => { saveEdit.reset(); setEditing(p); }}>
                  <Pencil className="h-4 w-4" />
                </IconButton>
                <IconButton variant="ghost" label={`Remove ${p.display_name}`} onClick={() => setRemoving(p)}>
                  <Trash2 className="h-4 w-4" />
                </IconButton>
              </li>
            ))}
          </ul>
        )}

        <div className="grid items-start gap-4 lg:grid-cols-2">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (name.trim()) createPlayer.mutate();
            }}
            className="space-y-3 rounded-3xl bg-surface p-5"
          >
            <h2 className="text-2xl font-bold">Add a player</h2>
            <label className="block text-sm font-bold">
              Name
              <input required value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. Aarav" className={cx(fieldClass, "mt-1")} />
            </label>
            <label className="block text-sm font-bold">
              Age <span className="font-medium text-soft">(optional; blank keeps cards family-friendly)</span>
              <input
                type="number"
                inputMode="numeric"
                min={5}
                max={120}
                value={age}
                onChange={(e) => {
                  setAge(e.target.value);
                  if (!e.target.value || Number(e.target.value) < 18) setAdultVerified(false);
                }}
                placeholder="e.g. 22"
                className={cx(fieldClass, "mt-1")}
              />
            </label>
            <label className={cx("flex min-h-11 items-center gap-3 text-sm font-semibold", !canVerifyAdult && "opacity-50")}>
              <input type="checkbox" disabled={!canVerifyAdult} checked={adultVerified} onChange={(e) => setAdultVerified(e.target.checked)} className="h-5 w-5 accent-[var(--brand)]" />
              Confirm 18+ Adult Mode eligibility and opt-in
            </label>
            <details>
              <summary className="min-h-8 cursor-pointer font-bold">Comfort limits</summary>
              <div className="mt-3 space-y-3">
                <label className="block text-sm font-bold">
                  Intensity up to {maxIntensity} of 5
                  <input type="range" min={1} max={5} value={maxIntensity} onChange={(e) => setMaxIntensity(Number(e.target.value))} className="mt-2 w-full accent-[var(--brand)]" />
                </label>
                <label className="flex min-h-11 items-center gap-3 text-sm font-semibold">
                  <input type="checkbox" checked={allowPhysicalContact} onChange={(e) => setAllowPhysicalContact(e.target.checked)} className="h-5 w-5 accent-[var(--brand)]" />
                  Dares with optional physical contact are OK
                </label>
                <input aria-label="Private topics to avoid" value={excludedTopics} onChange={(e) => setExcludedTopics(e.target.value)} placeholder="Private topics to avoid, separated by commas" className={fieldClass} />
              </div>
            </details>
            <Button type="submit" size="lg" className="w-full" disabled={createPlayer.isPending}>
              {createPlayer.isPending ? "Saving…" : "Save Player"}
            </Button>
          </form>

          {players.length >= 2 && (
            <section className="space-y-3 rounded-3xl bg-surface p-5">
              <h2 className="text-2xl font-bold">How they know each other</h2>
              <p className="text-sm text-soft">Couple and family cards only appear for pairs you describe. Only pick what both are happy with.</p>
              <RelationshipPicker
                players={players}
                connections={known.filter((r) => r.label_a_to_b !== "unspecified").map(asConnection)}
                labelFor={(a, b) => {
                  const row = rowFor(a, b);
                  return row ? labelFrom(asConnection(row), a) : "unspecified";
                }}
                onSet={(c) => saveRelationship.mutate(c)}
                onRemove={(c) => {
                  const row = rowFor(c.a, c.b);
                  if (row) forgetRelationship.mutate(row.id);
                }}
                busy={saveRelationship.isPending || forgetRelationship.isPending}
              />
            </section>
          )}
        </div>
      </div>

      <Sheet open={editing !== null} onClose={() => setEditing(null)} title="Edit player">
        {editing && (
          <form
            className="space-y-3"
            onSubmit={(e) => {
              e.preventDefault();
              if (editing.display_name.trim()) saveEdit.mutate(editing);
            }}
          >
            <label className="block text-sm font-bold">
              Name
              <input required value={editing.display_name} maxLength={60} onChange={(e) => setEditing({ ...editing, display_name: e.target.value })} className={cx(fieldClass, "mt-1")} />
            </label>
            <label className="block text-sm font-bold">
              Age <span className="font-medium text-soft">(blank keeps cards family-friendly)</span>
              <input
                type="number"
                inputMode="numeric"
                min={5}
                max={120}
                value={editing.age ?? ""}
                onChange={(e) => setEditing({ ...editing, age: e.target.value ? Number(e.target.value) : null })}
                className={cx(fieldClass, "mt-1")}
              />
            </label>
            {editing.age !== null && editing.age >= 18 && (
              <label className="flex min-h-11 items-center gap-3 text-sm font-semibold">
                <input type="checkbox" checked={editing.adult_verified} onChange={(e) => setEditing({ ...editing, adult_verified: e.target.checked })} className="h-5 w-5 accent-[var(--brand)]" />
                Confirm 18+ Adult Mode eligibility and opt-in
              </label>
            )}
            <label className="block text-sm font-bold">
              Intensity up to {editing.comfort_boundaries?.max_intensity ?? 5} of 5
              <input
                type="range"
                min={1}
                max={5}
                value={editing.comfort_boundaries?.max_intensity ?? 5}
                onChange={(e) => setEditing({ ...editing, comfort_boundaries: { ...editing.comfort_boundaries, max_intensity: Number(e.target.value) } })}
                className="mt-2 w-full accent-[var(--brand)]"
              />
            </label>
            <label className="flex min-h-11 items-center gap-3 text-sm font-semibold">
              <input
                type="checkbox"
                checked={editing.comfort_boundaries?.allow_physical_contact ?? true}
                onChange={(e) => setEditing({ ...editing, comfort_boundaries: { ...editing.comfort_boundaries, allow_physical_contact: e.target.checked } })}
                className="h-5 w-5 accent-[var(--brand)]"
              />
              Dares with optional physical contact are OK
            </label>
            <label className="block text-sm font-bold">
              Private topics to avoid
              <input
                defaultValue={(editing.comfort_boundaries?.excluded_topics ?? []).join(", ")}
                onChange={(e) =>
                  setEditing({
                    ...editing,
                    comfort_boundaries: { ...editing.comfort_boundaries, excluded_topics: e.target.value.split(",").map((t) => t.trim()).filter(Boolean) },
                  })
                }
                placeholder="Separated by commas"
                className={cx(fieldClass, "mt-1")}
              />
            </label>
            {saveEdit.isError && <Notice>{(saveEdit.error as Error).message}</Notice>}
            <Button type="submit" size="lg" className="w-full" disabled={saveEdit.isPending}>
              {saveEdit.isPending ? "Saving…" : "Save changes"}
            </Button>
          </form>
        )}
      </Sheet>

      <Sheet open={removing !== null} onClose={() => setRemoving(null)} title={`Remove ${removing?.display_name ?? ""}?`}>
        <p className="mb-4 text-soft">Past games keep their scores.</p>
        <div className="grid gap-2">
          <Button variant="danger" disabled={archivePlayer.isPending} onClick={() => removing && archivePlayer.mutate(removing.id)}>
            Remove player
          </Button>
          <Button variant="secondary" onClick={() => setRemoving(null)}>
            Keep
          </Button>
        </div>
      </Sheet>
    </AppShell>
  );
}
