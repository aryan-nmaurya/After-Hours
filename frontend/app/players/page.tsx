"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Trash2 } from "lucide-react";
import { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { Avatar, Button, EmptyState, IconButton, Notice, PageTitle, Sheet, Skeleton, cx, fieldClass } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { PlayerProfile, PlayerRelationship, RelationshipType } from "@/lib/types";

const RELATIONSHIP_LABELS: { value: RelationshipType; label: string }[] = [
  { value: "friends", label: "Friends" },
  { value: "best_friends", label: "Best friends" },
  { value: "partners", label: "Partners" },
  { value: "spouses", label: "Married" },
  { value: "siblings", label: "Siblings" },
  { value: "parent_child", label: "Parent and child" },
  { value: "relatives", label: "Relatives" },
  { value: "colleagues", label: "Colleagues" },
  { value: "acquaintances", label: "Acquaintances" },
  { value: "unspecified", label: "Not saying" },
];

export default function PlayersPage() {
  const qc = useQueryClient();
  const [name, setName] = useState("");
  const [age, setAge] = useState("");
  const [adultVerified, setAdultVerified] = useState(false);
  const [maxIntensity, setMaxIntensity] = useState(5);
  const [allowPhysicalContact, setAllowPhysicalContact] = useState(true);
  const [excludedTopics, setExcludedTopics] = useState("");
  const [relA, setRelA] = useState("");
  const [relB, setRelB] = useState("");
  const [relType, setRelType] = useState<RelationshipType>("friends");
  const [relConfirmed, setRelConfirmed] = useState(true);
  const [removing, setRemoving] = useState<PlayerProfile | null>(null);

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

  const saveRelationship = useMutation({
    mutationFn: () =>
      apiFetch("/relationships/bulk/", {
        method: "POST",
        body: JSON.stringify({
          relationships: [{ player_a: relA, player_b: relB, label_a_to_b: relType, confirmation_state: relConfirmed ? "confirmed" : "unconfirmed" }],
        }),
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["relationships"] }),
  });

  const playerMap = Object.fromEntries(players.map((p) => [p.id, p]));
  const canVerifyAdult = age !== "" && Number(age) >= 18;
  const error = createPlayer.error || archivePlayer.error || saveRelationship.error;
  const relationLabel = (value: RelationshipType) => RELATIONSHIP_LABELS.find((r) => r.value === value)?.label ?? value;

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
                  <span data-testid="player-card-name" className="block truncate text-lg font-extrabold">
                    {p.display_name}
                  </span>
                  <span className="text-sm text-soft">
                    <span className="capitalize">{p.age_band === "unknown" ? "Age not set" : p.age_band}</span>
                    {p.adult_verified ? " · 18+ confirmed" : ""}
                  </span>
                </span>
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
            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (relA && relB && relA !== relB) saveRelationship.mutate();
              }}
              className="space-y-3 rounded-3xl bg-surface p-5"
            >
              <h2 className="text-2xl font-bold">How they know each other</h2>
              <p className="text-sm text-soft">Couple and family cards only appear for pairs you describe.</p>
              <div className="grid grid-cols-2 gap-2">
                {([[relA, setRelA, "First player"], [relB, setRelB, "Second player"]] as const).map(([value, set, label]) => (
                  <select key={label} value={value} onChange={(e) => set(e.target.value)} aria-label={label} className={fieldClass}>
                    <option value="">{label}</option>
                    {players.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.display_name}
                      </option>
                    ))}
                  </select>
                ))}
              </div>
              <select value={relType} onChange={(e) => setRelType(e.target.value as RelationshipType)} aria-label="Relationship type" className={fieldClass}>
                {RELATIONSHIP_LABELS.map((r) => (
                  <option key={r.value} value={r.value}>
                    {r.label}
                  </option>
                ))}
              </select>
              <label className="flex min-h-11 items-center gap-3 text-sm font-semibold">
                <input type="checkbox" checked={relConfirmed} onChange={(e) => setRelConfirmed(e.target.checked)} className="h-5 w-5 accent-[var(--brand)]" />
                Both players confirm this
              </label>
              <Button type="submit" variant="secondary" className="w-full" disabled={!relA || !relB || relA === relB || saveRelationship.isPending}>
                Save relationship
              </Button>
              {relationships.length > 0 && (
                <ul className="space-y-1 pt-2">
                  {relationships.map((r) => (
                    <li key={r.id} className="flex items-center justify-between gap-2 rounded-2xl bg-raised px-4 py-2 text-sm">
                      <span className="min-w-0 truncate font-bold">
                        {playerMap[r.player_a]?.display_name ?? "Removed player"} &amp; {playerMap[r.player_b]?.display_name ?? "Removed player"}
                      </span>
                      <span className="shrink-0 text-soft">
                        {relationLabel(r.label_a_to_b)}
                        {r.confirmation_state === "confirmed" ? "" : " · unconfirmed"}
                      </span>
                    </li>
                  ))}
                </ul>
              )}
            </form>
          )}
        </div>
      </div>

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
