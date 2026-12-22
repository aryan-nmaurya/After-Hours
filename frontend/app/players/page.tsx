"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, ShieldAlert, Trash2, Users } from "lucide-react";
import { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { apiFetch } from "@/lib/api";
import {
  PlayerProfile,
  PlayerRelationship,
  RelationshipType,
} from "@/lib/types";

const RELATIONSHIP_LABELS: { value: RelationshipType; label: string }[] = [
  { value: "friends", label: "Friends" },
  { value: "best_friends", label: "Best Friends" },
  { value: "partners", label: "Partners (Confirmed)" },
  { value: "spouses", label: "Spouses (Confirmed)" },
  { value: "siblings", label: "Siblings" },
  { value: "parent_child", label: "Parent -> Child" },
  { value: "relatives", label: "Relatives" },
  { value: "colleagues", label: "Colleagues" },
  { value: "acquaintances", label: "Acquaintances" },
  { value: "unspecified", label: "Unspecified" },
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

  const { data: players = [] } = useQuery({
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
    mutationFn: (id: string) =>
      apiFetch(`/players/${id}/`, {
        method: "PATCH",
        body: JSON.stringify({ is_archived: true }),
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["players"] }),
  });

  const saveRelationship = useMutation({
    mutationFn: () =>
      apiFetch("/relationships/bulk/", {
        method: "POST",
        body: JSON.stringify({
          relationships: [
            {
              player_a: relA,
              player_b: relB,
              label_a_to_b: relType,
              confirmation_state: relConfirmed ? "confirmed" : "unconfirmed",
            },
          ],
        }),
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["relationships"] }),
  });

  const playerMap = Object.fromEntries(players.map((p) => [p.id, p]));
  const parsedAge = age ? Number(age) : null;
  const canVerifyAdult = parsedAge !== null && parsedAge >= 18;

  return (
    <AppShell>
      <div className="space-y-8">
        <div>
          <h1 className="font-[family-name:var(--font-display)] text-2xl sm:text-3xl font-bold">
            Players &amp; Relationships
          </h1>
          <p className="text-sm text-[var(--text-secondary)] mt-1">
            Add your regular crew once. Sensitive pair tags require explicit confirmation; unknown
            pairs receive universal prompts only.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Add Player Form */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (name.trim()) createPlayer.mutate();
            }}
            className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 space-y-4"
          >
            <h2 className="font-[family-name:var(--font-display)] font-bold text-lg flex items-center gap-2">
              <Plus className="h-5 w-5 text-violet-400" />
              Add Player Profile
            </h2>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                  Display Name
                </label>
                <input
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Aarav"
                  className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-sm min-h-[44px]"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                  Age (optional; blank = safe mode)
                </label>
                <input
                  type="number"
                  min={5}
                  max={120}
                  value={age}
                  onChange={(e) => {
                    setAge(e.target.value);
                    if (!e.target.value || Number(e.target.value) < 18) setAdultVerified(false);
                  }}
                  placeholder="e.g. 22"
                  className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-sm min-h-[44px]"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                  Max Comfort Intensity ({maxIntensity}/5)
                </label>
                <input
                  type="range"
                  min={1}
                  max={5}
                  value={maxIntensity}
                  onChange={(e) => setMaxIntensity(Number(e.target.value))}
                  className="w-full mt-2 accent-violet-500"
                />
              </div>
            </div>

            <label
              className={`flex items-center gap-3 rounded-xl border p-3 min-h-[44px] ${
                canVerifyAdult
                  ? "border-amber-500/40 bg-amber-500/10 cursor-pointer"
                  : "border-[var(--border-subtle)] opacity-50 cursor-not-allowed"
              }`}
            >
              <input
                type="checkbox"
                disabled={!canVerifyAdult}
                checked={adultVerified}
                onChange={(e) => setAdultVerified(e.target.checked)}
                className="h-4 w-4 accent-amber-500"
              />
              <span className="text-xs sm:text-sm">
                Confirm 18+ Adult Mode eligibility &amp; opt-in
              </span>
            </label>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <label className="flex items-center gap-2 rounded-xl border border-[var(--border-subtle)] p-3 min-h-[44px] cursor-pointer text-xs">
                <input
                  type="checkbox"
                  checked={allowPhysicalContact}
                  onChange={(e) => setAllowPhysicalContact(e.target.checked)}
                  className="h-4 w-4 accent-teal-500"
                />
                <span>Allow optional physical-contact dares</span>
              </label>
              <input
                value={excludedTopics}
                onChange={(e) => setExcludedTopics(e.target.value)}
                placeholder="Private excluded topics (comma-separated)"
                className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-xs min-h-[44px]"
              />
            </div>

            <button
              type="submit"
              disabled={createPlayer.isPending}
              className="w-full min-h-[44px] rounded-xl bg-violet-600 hover:bg-violet-500 text-white font-semibold text-sm transition-colors"
            >
              {createPlayer.isPending ? "Saving..." : "Save Player"}
            </button>
          </form>

          {/* Pairwise Relationship Editor */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (relA && relB && relA !== relB) saveRelationship.mutate();
            }}
            className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 space-y-4"
          >
            <h2 className="font-[family-name:var(--font-display)] font-bold text-lg flex items-center gap-2">
              <Users className="h-5 w-5 text-pink-400" />
              Map Pairwise Relationship
            </h2>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <select
                value={relA}
                onChange={(e) => setRelA(e.target.value)}
                aria-label="First player"
                className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-sm min-h-[44px]"
              >
                <option value="">Select Player A</option>
                {players.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.display_name}
                  </option>
                ))}
              </select>
              <select
                value={relB}
                onChange={(e) => setRelB(e.target.value)}
                aria-label="Second player"
                className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-sm min-h-[44px]"
              >
                <option value="">Select Player B</option>
                {players.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.display_name}
                  </option>
                ))}
              </select>
            </div>

            <select
              value={relType}
              onChange={(e) => setRelType(e.target.value as RelationshipType)}
              aria-label="Relationship type"
              className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-sm min-h-[44px]"
            >
              {RELATIONSHIP_LABELS.map((r) => (
                <option key={r.value} value={r.value}>
                  {r.label}
                </option>
              ))}
            </select>

            <label className="flex items-center gap-3 rounded-xl border border-[var(--border-subtle)] p-3 min-h-[44px] cursor-pointer">
              <input
                type="checkbox"
                checked={relConfirmed}
                onChange={(e) => setRelConfirmed(e.target.checked)}
                className="h-4 w-4 accent-teal-500"
              />
              <span className="text-xs sm:text-sm">
                Both players confirm this relationship label
              </span>
            </label>

            <button
              type="submit"
              disabled={!relA || !relB || relA === relB || saveRelationship.isPending}
              className="w-full min-h-[44px] rounded-xl bg-pink-600 hover:bg-pink-500 disabled:opacity-40 text-white font-semibold text-sm transition-colors"
            >
              Save Pair Mapping
            </button>
          </form>
        </div>

        {/* Saved Players List */}
        <section className="space-y-3">
          <h2 className="font-[family-name:var(--font-display)] text-xl font-bold">
            Saved Players ({players.length})
          </h2>
          {players.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-[var(--border-subtle)] p-8 text-center text-sm text-[var(--text-secondary)]">
              No saved players yet—add your first player above or quick-add guests during game setup.
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {players.map((p) => (
                <div
                  key={p.id}
                  className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-4 flex items-center justify-between gap-3"
                >
                  <div className="min-w-0">
                    <p data-testid="player-card-name" className="font-semibold truncate">{p.display_name}</p>
                    <p className="text-xs text-[var(--text-secondary)]">
                      {p.age ? `${p.age} yrs · ` : ""}
                      {p.age_band.toUpperCase()}
                      {p.adult_verified ? " · 18+ Opted-in" : ""}
                    </p>
                  </div>
                  <button
                    type="button"
                    aria-label={`Archive ${p.display_name}`}
                    onClick={() => archivePlayer.mutate(p.id)}
                    className="min-h-[44px] min-w-[44px] flex items-center justify-center rounded-xl text-[var(--text-secondary)] hover:text-rose-400 hover:bg-rose-500/10"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* Mapped Relationships List */}
        {relationships.length > 0 && (
          <section className="space-y-3">
            <h2 className="font-[family-name:var(--font-display)] text-xl font-bold">
              Active Pair Mappings ({relationships.length})
            </h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {relationships.map((r) => (
                <div
                  key={r.id}
                  className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-4 flex items-center justify-between gap-2 text-sm"
                >
                  <div>
                    <span className="font-semibold">
                      {playerMap[r.player_a]?.display_name || "Player"}
                    </span>{" "}
                    &harr;{" "}
                    <span className="font-semibold">
                      {playerMap[r.player_b]?.display_name || "Player"}
                    </span>
                    <p className="text-xs text-[var(--text-secondary)] mt-0.5">
                      {r.label_a_to_b} ·{" "}
                      <span
                        className={
                          r.confirmation_state === "confirmed" ? "text-teal-400" : "text-amber-400"
                        }
                      >
                        {r.confirmation_state}
                      </span>
                    </p>
                  </div>
                  {r.confirmation_state !== "confirmed" && (
                    <ShieldAlert className="h-4 w-4 text-amber-400 shrink-0" />
                  )}
                </div>
              ))}
            </div>
          </section>
        )}
      </div>
    </AppShell>
  );
}
