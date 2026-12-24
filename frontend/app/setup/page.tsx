"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  Check,
  Flame,
  Plus,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useMemo, useRef, useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { GameEmblem } from "@/components/games/GameArtwork";
import { MOOD_CATALOGUE } from "@/features/games/pilotPack";
import { listOfflineGameDefinitions } from "@/features/games/registry";
import { apiFetch } from "@/lib/api";
import { loadLocalDraft, saveLocalDraft } from "@/lib/offline-db";
import {
  DeviceMode,
  GameDefinition,
  GameSessionSnapshot,
  MaturityMode,
  MoodMode,
  PlayerProfile,
  PlayerRelationship,
  RelationshipType,
  RotationMode,
  SavedGroup,
} from "@/lib/types";

const STEP_TITLES = [
  "Select Players",
  "Pair Relationships",
  "Safety & Vibe",
  "Choose Games",
  "Rotation & Mode",
  "Review & Launch",
];

function SetupWizardInner() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const preGame = searchParams.get("game");
  const preGroup = searchParams.get("group");

  const [step, setStep] = useState(0);
  const [selectedPlayerIds, setSelectedPlayerIds] = useState<string[]>([]);
  const [guestNames, setGuestNames] = useState<string[]>([]);
  const [newGuestName, setNewGuestName] = useState("");
  const [quickPlayerName, setQuickPlayerName] = useState("");
  const [quickPlayerAge, setQuickPlayerAge] = useState("");
  const [quickAdultVerified, setQuickAdultVerified] = useState(false);

  const [maturityMode, setMaturityMode] = useState<MaturityMode>("normal");
  const [moodMode, setMoodMode] = useState<MoodMode>("mix");
  const [moods, setMoods] = useState<string[]>(["funny", "icebreaker"]);
  const [maxIntensity, setMaxIntensity] = useState(3);
  const [selectedGames, setSelectedGames] = useState<string[]>(
    preGame ? [preGame] : ["truth_or_dare"]
  );
  const [rotationMode, setRotationMode] = useState<RotationMode>("random");
  const [roundLimit, setRoundLimit] = useState<number | null>(10);
  const [deviceMode, setDeviceMode] = useState<DeviceMode>("pass_the_phone");
  const [saveAsGroupName, setSaveAsGroupName] = useState("");
  const [pairDrafts, setPairDrafts] = useState<Record<string, RelationshipType>>({});
  const [launchError, setLaunchError] = useState("");

  const { data: players = [], refetch: refetchPlayers } = useQuery({
    queryKey: ["players"],
    queryFn: () => apiFetch<PlayerProfile[]>("/players/"),
  });

  const { data: relationships = [], refetch: refetchRels } = useQuery({
    queryKey: ["relationships"],
    queryFn: () => apiFetch<PlayerRelationship[]>("/relationships/"),
  });

  const { data: groups = [] } = useQuery({
    queryKey: ["groups"],
    queryFn: () => apiFetch<SavedGroup[]>("/groups/"),
  });

  const { data: games = [] } = useQuery({
    queryKey: ["games"],
    queryFn: () => apiFetch<GameDefinition[]>("/games/"),
    placeholderData: listOfflineGameDefinitions(),
  });

  const draftLoadedRef = useRef(false);
  const groupAppliedRef = useRef(false);

  // Restore draft from IndexedDB or group param (once)
  useEffect(() => {
    if (preGroup) {
      if (groupAppliedRef.current || groups.length === 0) return;
      const grp = groups.find((g) => g.id === preGroup);
      if (grp) {
        groupAppliedRef.current = true;
        setSelectedPlayerIds(grp.players.map((p) => p.id));
        const cfg = grp.default_config || {};
        if (cfg.maturity_mode) setMaturityMode(cfg.maturity_mode as MaturityMode);
        draftLoadedRef.current = true;
      }
      return;
    }
    if (draftLoadedRef.current) return;
    let cancelled = false;
    loadLocalDraft<Record<string, unknown>>("setup_wizard_draft")
      .then((d) => {
        if (cancelled || !d) return;
        if (Array.isArray(d.selectedPlayerIds))
          setSelectedPlayerIds(d.selectedPlayerIds as string[]);
        if (Array.isArray(d.guestNames)) setGuestNames(d.guestNames as string[]);
        if (d.maturityMode) setMaturityMode(d.maturityMode as MaturityMode);
        if (Array.isArray(d.selectedGames) && !preGame)
          setSelectedGames(d.selectedGames as string[]);
      })
      .finally(() => {
        if (!cancelled) draftLoadedRef.current = true;
      });
    return () => {
      cancelled = true;
    };
  }, [preGroup, groups, preGame]);

  // Autosave wizard draft after initial hydration completes
  useEffect(() => {
    if (!draftLoadedRef.current) return;
    saveLocalDraft("setup_wizard_draft", {
      selectedPlayerIds,
      guestNames,
      maturityMode,
      selectedGames,
      rotationMode,
      roundLimit,
      deviceMode,
    });
  }, [
    selectedPlayerIds,
    guestNames,
    maturityMode,
    selectedGames,
    rotationMode,
    roundLimit,
    deviceMode,
  ]);

  const selectedProfiles = useMemo(
    () => players.filter((p) => selectedPlayerIds.includes(p.id)),
    [players, selectedPlayerIds]
  );

  const totalParticipants = selectedProfiles.length + guestNames.length;

  const maxAllowedMaturity: MaturityMode = useMemo(() => {
    if (totalParticipants === 0 || guestNames.length > 0) return "normal";
    const bands = selectedProfiles.map((p) => p.age_band);
    if (bands.includes("child") || bands.includes("unknown")) return "normal";
    if (bands.includes("teen")) return "teen";
    if (selectedProfiles.every((p) => p.age_band === "adult" && p.adult_verified)) return "adult";
    return "teen";
  }, [selectedProfiles, guestNames.length, totalParticipants]);

  useEffect(() => {
    const order: MaturityMode[] = ["normal", "teen", "adult"];
    if (order.indexOf(maturityMode) > order.indexOf(maxAllowedMaturity)) {
      setMaturityMode(maxAllowedMaturity);
    }
    if (maxAllowedMaturity !== "adult") {
      setMoods((prev) => {
        if (!prev.includes("spicy")) return prev;
        const cleaned = prev.filter((x) => x !== "spicy");
        return cleaned.length ? cleaned : ["funny"];
      });
    }
  }, [maxAllowedMaturity, maturityMode]);

  const eligibleSelectedGames = useMemo(() => {
    if (games.length === 0) return selectedGames;
    const minPlayersBySlug = new Map(games.map((g) => [g.slug, g.min_players]));
    return selectedGames.filter((slug) => {
      const minP = minPlayersBySlug.get(slug);
      return minP !== undefined && totalParticipants >= minP;
    });
  }, [games, selectedGames, totalParticipants]);

  // Drop games that become ineligible when players are removed or preselected with too few players
  useEffect(() => {
    if (games.length === 0 || totalParticipants < 2) return;
    if (eligibleSelectedGames.length !== selectedGames.length) {
      setSelectedGames(eligibleSelectedGames);
    }
  }, [games.length, totalParticipants, eligibleSelectedGames, selectedGames.length]);

  const missingPairs = useMemo(() => {
    const mapped = new Set(
      relationships.map((r) =>
        r.player_a < r.player_b ? `${r.player_a}:${r.player_b}` : `${r.player_b}:${r.player_a}`
      )
    );
    const out: { a: PlayerProfile; b: PlayerProfile; key: string }[] = [];
    for (let i = 0; i < selectedProfiles.length; i++) {
      for (let j = i + 1; j < selectedProfiles.length; j++) {
        const pA = selectedProfiles[i];
        const pB = selectedProfiles[j];
        const key = pA.id < pB.id ? `${pA.id}:${pB.id}` : `${pB.id}:${pA.id}`;
        if (!mapped.has(key)) out.push({ a: pA, b: pB, key });
      }
    }
    return out;
  }, [selectedProfiles, relationships]);

  const addQuickPlayer = useMutation({
    mutationFn: () =>
      apiFetch<PlayerProfile>("/players/", {
        method: "POST",
        body: JSON.stringify({
          display_name: quickPlayerName.trim(),
          age: quickPlayerAge ? Number(quickPlayerAge) : null,
          adult_verified: quickAdultVerified,
        }),
      }),
    onSuccess: (created) => {
      setQuickPlayerName("");
      setQuickPlayerAge("");
      setQuickAdultVerified(false);
      setSelectedPlayerIds((prev) => [...prev, created.id]);
      refetchPlayers();
    },
  });

  const startSessionMutation = useMutation({
    mutationFn: async () => {
      setLaunchError("");
      // Save any pair drafts
      const relPayloads = missingPairs
        .filter((pair) => pairDrafts[pair.key] && pairDrafts[pair.key] !== "unspecified")
        .map((pair) => ({
          player_a: pair.a.id,
          player_b: pair.b.id,
          label_a_to_b: pairDrafts[pair.key],
          confirmation_state: "confirmed",
        }));
      if (relPayloads.length > 0) {
        await apiFetch("/relationships/bulk/", {
          method: "POST",
          body: JSON.stringify({ relationships: relPayloads }),
        });
        await refetchRels();
      }

      if (saveAsGroupName.trim() && selectedPlayerIds.length >= 2) {
        await apiFetch("/groups/", {
          method: "POST",
          body: JSON.stringify({
            name: saveAsGroupName.trim(),
            player_ids: selectedPlayerIds,
            default_config: { maturity_mode: maturityMode },
          }),
        }).catch(() => undefined);
      }

      const draft = await apiFetch<GameSessionSnapshot>("/sessions/", {
        method: "POST",
        body: JSON.stringify({
          player_ids: selectedPlayerIds,
          guest_names: guestNames,
          maturity_mode: maturityMode,
          selected_games: eligibleSelectedGames,
          rotation_mode: eligibleSelectedGames.length === 1 ? "single" : rotationMode,
          round_limit: roundLimit,
          device_mode: deviceMode,
          mood_mode: moodMode,
          selected_moods: moodMode === "surprise" ? [] : moods,
          moods: moodMode === "surprise" ? [] : moods,
          max_intensity: maxIntensity,
        }),
      });
      const started = await apiFetch<GameSessionSnapshot>(`/sessions/${draft.id}/start/`, {
        method: "POST",
      });
      return started;
    },
    onSuccess: (started) => {
      router.push(`/play/${started.id}`);
    },
    onError: (err: Error) => {
      setLaunchError(err.message || "Could not launch session.");
    },
  });

  const canProceedFromStep = () => {
    if (step === 0) return totalParticipants >= 2;
    if (step === 3) return eligibleSelectedGames.length >= 1;
    return true;
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between gap-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-violet-400">
              Step {step + 1} of {STEP_TITLES.length}
            </p>
            <h1 className="font-[family-name:var(--font-display)] text-2xl sm:text-3xl font-bold">
              {STEP_TITLES[step]}
            </h1>
          </div>
          <div className="hidden sm:flex items-center gap-1.5">
            {STEP_TITLES.map((title, idx) => (
              <button
                key={title}
                type="button"
                onClick={() => idx <= step && setStep(idx)}
                className={`h-2.5 rounded-full transition-all ${
                  idx === step
                    ? "w-8 bg-violet-500"
                    : idx < step
                    ? "w-4 bg-teal-400"
                    : "w-4 bg-[var(--bg-elevated)]"
                }`}
                aria-label={title}
              />
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Active Step Pane */}
          <div className="lg:col-span-2 rounded-3xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 sm:p-6 space-y-5">
            {step === 0 && (
              <div className="space-y-5">
                <div className="space-y-2">
                  <p className="text-sm font-medium">Saved Players (select 2+):</p>
                  <div className="flex flex-wrap gap-2">
                    {players.map((p) => {
                      const active = selectedPlayerIds.includes(p.id);
                      return (
                        <button
                          key={p.id}
                          type="button"
                          onClick={() =>
                            setSelectedPlayerIds((prev) =>
                              prev.includes(p.id) ? prev.filter((x) => x !== p.id) : [...prev, p.id]
                            )
                          }
                          className={`min-h-[44px] px-4 rounded-xl text-sm font-medium border flex items-center gap-2 transition-colors ${
                            active
                              ? "bg-violet-600/25 border-violet-400 text-violet-100"
                              : "bg-[var(--bg-elevated)] border-[var(--border-subtle)] text-[var(--text-secondary)]"
                          }`}
                        >
                          {active && <Check className="h-4 w-4 text-teal-400" />}
                          <span>{p.display_name}</span>
                          <span className="text-[11px] opacity-75">({p.age_band})</span>
                        </button>
                      );
                    })}
                  </div>
                </div>

                {/* Quick Create Saved Player inline */}
                <div className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-4 space-y-3">
                  <p className="text-xs font-semibold uppercase tracking-wider text-[var(--text-secondary)]">
                    Quick-Create Player Profile
                  </p>
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                    <input
                      value={quickPlayerName}
                      onChange={(e) => setQuickPlayerName(e.target.value)}
                      placeholder="Name"
                      className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-2 text-sm min-h-[44px]"
                    />
                    <input
                      type="number"
                      min={5}
                      max={120}
                      value={quickPlayerAge}
                      onChange={(e) => setQuickPlayerAge(e.target.value)}
                      placeholder="Age (optional)"
                      className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-2 text-sm min-h-[44px]"
                    />
                    <button
                      type="button"
                      disabled={!quickPlayerName.trim() || addQuickPlayer.isPending}
                      onClick={() => addQuickPlayer.mutate()}
                      className="min-h-[44px] rounded-xl bg-violet-600 hover:bg-violet-500 text-white text-sm font-semibold flex items-center justify-center gap-1"
                    >
                      <Plus className="h-4 w-4" />
                      Add Player
                    </button>
                  </div>
                  {quickPlayerAge && Number(quickPlayerAge) >= 18 && (
                    <label className="flex items-center gap-2 text-xs cursor-pointer">
                      <input
                        type="checkbox"
                        checked={quickAdultVerified}
                        onChange={(e) => setQuickAdultVerified(e.target.checked)}
                        className="h-4 w-4 accent-amber-500"
                      />
                      Confirm 18+ Adult Mode opt-in for this player
                    </label>
                  )}
                  {addQuickPlayer.isError && (
                    <p className="text-xs text-rose-400">
                      {(addQuickPlayer.error as Error)?.message || "Could not add player."}
                    </p>
                  )}
                </div>

                {/* Temporary Guest Players */}
                <div className="space-y-2">
                  <p className="text-xs font-medium text-[var(--text-secondary)]">
                    Or add temporary session guests (caps session to Normal safe mode):
                  </p>
                  <div className="flex gap-2">
                    <input
                      value={newGuestName}
                      onChange={(e) => setNewGuestName(e.target.value)}
                      placeholder="Guest name"
                      className="flex-1 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm min-h-[44px]"
                    />
                    <button
                      type="button"
                      onClick={() => {
                        if (newGuestName.trim()) {
                          setGuestNames((prev) => [...prev, newGuestName.trim()]);
                          setNewGuestName("");
                        }
                      }}
                      className="min-h-[44px] px-4 rounded-xl bg-[var(--bg-elevated)] border border-[var(--border-subtle)] text-sm font-medium"
                    >
                      Add Guest
                    </button>
                  </div>
                  {guestNames.length > 0 && (
                    <div className="flex flex-wrap gap-2 pt-1">
                      {guestNames.map((g, i) => (
                        <span
                          key={`${g}-${i}`}
                          className="inline-flex items-center gap-2 rounded-full bg-teal-500/15 border border-teal-500/30 px-3 py-1 text-xs text-teal-200"
                        >
                          {g} (Guest)
                          <button
                            type="button"
                            onClick={() =>
                              setGuestNames((prev) => prev.filter((_, idx) => idx !== i))
                            }
                            aria-label={`Remove ${g}`}
                          >
                            &times;
                          </button>
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            )}

            {step === 1 && (
              <div className="space-y-4">
                <p className="text-sm text-[var(--text-secondary)]">
                  Known relationships reuse saved mappings. Unmapped pairs receive universal
                  questions unless tagged below.
                </p>
                {missingPairs.length === 0 ? (
                  <div className="rounded-2xl border border-teal-500/30 bg-teal-500/10 p-5 text-sm text-teal-200 flex items-center gap-3">
                    <ShieldCheck className="h-5 w-5 shrink-0" />
                    <span>All selected player pairs are mapped or using universal guest rules!</span>
                  </div>
                ) : (
                  <div className="space-y-3">
                    <div className="flex flex-wrap gap-2">
                      <button
                        type="button"
                        onClick={() => {
                          const next: Record<string, RelationshipType> = {};
                          missingPairs.forEach((p) => (next[p.key] = "friends"));
                          setPairDrafts(next);
                        }}
                        className="min-h-[44px] px-4 rounded-xl bg-[var(--bg-elevated)] border border-[var(--border-subtle)] text-xs font-medium"
                      >
                        Set all missing to Friends
                      </button>
                    </div>
                    {missingPairs.map((pair) => (
                      <div
                        key={pair.key}
                        className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3"
                      >
                        <span className="text-sm font-medium">
                          {pair.a.display_name} &harr; {pair.b.display_name}
                        </span>
                        <select
                          value={pairDrafts[pair.key] || "unspecified"}
                          onChange={(e) =>
                            setPairDrafts((prev) => ({
                              ...prev,
                              [pair.key]: e.target.value as RelationshipType,
                            }))
                          }
                          className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-2 text-sm min-h-[44px]"
                        >
                          <option value="unspecified">Unspecified (Universal only)</option>
                          <option value="friends">Friends</option>
                          <option value="best_friends">Best Friends</option>
                          <option value="partners">Partners (Confirmed)</option>
                          <option value="spouses">Spouses (Confirmed)</option>
                          <option value="siblings">Siblings</option>
                          <option value="parent_child">Parent / Child</option>
                          <option value="colleagues">Colleagues</option>
                        </select>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {step === 2 && (
              <div className="space-y-5">
                <div className="space-y-2">
                  <label className="text-sm font-semibold block">Maturity Mode</label>
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    {(["normal", "teen", "adult"] as MaturityMode[]).map((mode) => {
                      const order: MaturityMode[] = ["normal", "teen", "adult"];
                      const disabled = order.indexOf(mode) > order.indexOf(maxAllowedMaturity);
                      return (
                        <button
                          key={mode}
                          type="button"
                          disabled={disabled}
                          onClick={() => {
                            setMaturityMode(mode);
                            if (mode !== "adult") {
                              setMoods((prev) => {
                                const cleaned = prev.filter((x) => x !== "spicy");
                                return cleaned.length ? cleaned : ["funny"];
                              });
                            }
                          }}
                          className={`rounded-2xl border p-4 text-left min-h-[72px] transition-colors ${
                            maturityMode === mode
                              ? "border-violet-400 bg-violet-600/20"
                              : disabled
                              ? "border-[var(--border-subtle)] opacity-40 cursor-not-allowed"
                              : "border-[var(--border-subtle)] bg-[var(--bg-elevated)]"
                          }`}
                        >
                          <p className="font-semibold capitalize">{mode}</p>
                          <p className="text-xs text-[var(--text-secondary)] mt-0.5">
                            {mode === "normal"
                              ? "Family-friendly (all ages)"
                              : mode === "teen"
                              ? "13+ social & chaotic"
                              : "18+ verified adults only"}
                          </p>
                        </button>
                      );
                    })}
                  </div>
                  {maxAllowedMaturity !== "adult" && (
                    <p className="text-xs text-amber-300 flex items-center gap-1.5">
                      <AlertTriangle className="h-4 w-4 shrink-0" />
                      <span>
                        Capped at {maxAllowedMaturity.toUpperCase()} due to participant age or
                        unverified adult opt-in.
                      </span>
                    </p>
                  )}
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="text-sm font-semibold block mb-2">
                      Max Intensity ({maxIntensity}/5)
                    </label>
                    <input
                      type="range"
                      min={1}
                      max={5}
                      value={maxIntensity}
                      onChange={(e) => setMaxIntensity(Number(e.target.value))}
                      className="w-full mt-2 accent-pink-500"
                    />
                  </div>
                </div>

                <div className="space-y-3">
                  <div>
                    <p className="text-sm font-semibold mb-2">Mood Mode</p>
                    <div className="grid grid-cols-3 gap-2">
                      {(
                        [
                          { id: "single", title: "Single Mood", sub: "One steady vibe" },
                          { id: "mix", title: "Mix Moods", sub: "Dynamic rotation" },
                          { id: "surprise", title: "Surprise Me", sub: "Zero spoilers" },
                        ] as const
                      ).map((opt) => (
                        <button
                          key={opt.id}
                          type="button"
                          onClick={() => {
                            setMoodMode(opt.id);
                            if (opt.id === "single" && moods.length > 1) {
                              setMoods([moods[0]]);
                            } else if (opt.id === "mix" && moods.length === 0) {
                              setMoods(["funny", "reckless"]);
                            }
                          }}
                          className={`min-h-[56px] p-2.5 rounded-xl border text-left transition ${
                            moodMode === opt.id
                              ? "border-pink-400 bg-pink-500/20 text-pink-100"
                              : "border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[var(--text-secondary)]"
                          }`}
                        >
                          <p className="text-xs font-semibold">{opt.title}</p>
                          <p className="text-[11px] opacity-75">{opt.sub}</p>
                        </button>
                      ))}
                    </div>
                  </div>

                  {moodMode === "surprise" ? (
                    <div className="rounded-2xl border border-violet-400/40 bg-violet-500/10 p-4 text-xs text-violet-200 flex items-center gap-2.5">
                      <Sparkles className="h-4 w-4 text-pink-400 shrink-0" />
                      <span>
                        Surprise Mode blends all eligible vibes for your group dynamically—no upcoming moods are spoiled beforehand.
                      </span>
                    </div>
                  ) : (
                    <div>
                      <p className="text-xs text-[var(--text-secondary)] mb-2">
                        {moodMode === "single"
                          ? "Pick one mood card for this session:"
                          : "Select two or more moods to mix unpredictably:"}
                      </p>
                      <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                        {MOOD_CATALOGUE.map((m) => {
                          const locked = m.adultOnly && maturityMode !== "adult";
                          const active = moods.includes(m.id) && !locked;
                          return (
                            <button
                              key={m.id}
                              type="button"
                              disabled={locked}
                              onClick={() => {
                                if (locked) return;
                                if (moodMode === "single") {
                                  setMoods([m.id]);
                                  return;
                                }
                                setMoods((prev) => {
                                  if (prev.includes(m.id)) {
                                    const filtered = prev.filter((x) => x !== m.id);
                                    return filtered.length ? filtered : [m.id];
                                  }
                                  return [...prev, m.id];
                                });
                              }}
                              className={`min-h-[56px] p-2.5 rounded-xl border text-left transition ${
                                active
                                  ? "bg-pink-500/20 border-pink-400 text-pink-100"
                                  : locked
                                    ? "bg-[var(--bg-elevated)]/40 border-[var(--border-subtle)] text-[var(--text-secondary)] opacity-45 cursor-not-allowed"
                                    : "bg-[var(--bg-elevated)] border-[var(--border-subtle)] text-[var(--text-secondary)] hover:border-pink-400/50"
                              }`}
                            >
                              <p className="text-xs font-semibold">{m.label}</p>
                              <p className="text-[11px] opacity-75 leading-snug">{m.tagline}</p>
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}

            {step === 3 && (
              <div className="space-y-4">
                <p className="text-sm text-[var(--text-secondary)]">
                  Pick one game or mix several into one rotation. Ineligible games are disabled with
                  reasons.
                </p>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {games.map((g) => {
                    const ineligible = totalParticipants < g.min_players;
                    const active = selectedGames.includes(g.slug) && !ineligible;
                    return (
                      <button
                        key={g.slug}
                        type="button"
                        disabled={ineligible}
                        onClick={() =>
                          setSelectedGames((prev) =>
                            prev.includes(g.slug)
                              ? prev.filter((x) => x !== g.slug)
                              : [...prev, g.slug]
                          )
                        }
                        className={`rounded-2xl border p-3.5 text-left flex items-center gap-3 min-h-[68px] transition-all ${
                          ineligible
                            ? "border-[var(--border-subtle)] opacity-45 cursor-not-allowed"
                            : active
                            ? "border-violet-400 bg-violet-600/20"
                            : "border-[var(--border-subtle)] bg-[var(--bg-elevated)]"
                        }`}
                      >
                        <GameEmblem slug={g.slug} size="sm" />
                        <div className="min-w-0 flex-1">
                          <p className="font-semibold text-sm truncate">{g.name}</p>
                          <p className="text-xs text-[var(--text-secondary)]">
                            {ineligible ? `Requires ${g.min_players}+ players` : g.tagline}
                          </p>
                        </div>
                        {active && <Check className="h-4 w-4 text-teal-400 shrink-0" />}
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {step === 4 && (
              <div className="space-y-5">
                <div>
                  <label className="text-sm font-semibold block mb-2">Game Rotation</label>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                    {(["random", "sequential", "weighted", "manual"] as RotationMode[]).map(
                      (mode) => (
                        <button
                          key={mode}
                          type="button"
                          onClick={() => setRotationMode(mode)}
                          className={`min-h-[44px] rounded-xl border text-sm font-medium capitalize ${
                            rotationMode === mode
                              ? "border-violet-400 bg-violet-600/20"
                              : "border-[var(--border-subtle)] bg-[var(--bg-elevated)]"
                          }`}
                        >
                          {mode}
                        </button>
                      )
                    )}
                  </div>
                </div>

                <div>
                  <label className="text-sm font-semibold block mb-2">Session Length</label>
                  <div className="flex flex-wrap gap-2">
                    {[null, 5, 10, 15, 25].map((cap) => (
                      <button
                        key={String(cap)}
                        type="button"
                        onClick={() => setRoundLimit(cap)}
                        className={`min-h-[44px] px-4 rounded-xl border text-sm font-medium ${
                          roundLimit === cap
                            ? "border-teal-400 bg-teal-500/20 text-teal-200"
                            : "border-[var(--border-subtle)] bg-[var(--bg-elevated)]"
                        }`}
                      >
                        {cap === null ? "Unlimited Rounds" : `${cap} Rounds`}
                      </button>
                    ))}
                  </div>
                </div>

                <div>
                  <label className="text-sm font-semibold block mb-2">Device Mode</label>
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                    {(
                      [
                        ["pass_the_phone", "Pass-the-Phone"],
                        ["multi_device", "Multi-Device Room"],
                        ["tv_display", "TV Display"],
                      ] as [DeviceMode, string][]
                    ).map(([val, label]) => (
                      <button
                        key={val}
                        type="button"
                        onClick={() => setDeviceMode(val)}
                        className={`min-h-[44px] px-3 rounded-xl border text-sm font-medium ${
                          deviceMode === val
                            ? "border-pink-400 bg-pink-500/20"
                            : "border-[var(--border-subtle)] bg-[var(--bg-elevated)]"
                        }`}
                      >
                        {label}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {step === 5 && (
              <div className="space-y-4">
                <div className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-4 space-y-2 text-sm">
                  <p>
                    <strong>Players ({totalParticipants}):</strong>{" "}
                    {[...selectedProfiles.map((p) => p.display_name), ...guestNames].join(", ")}
                  </p>
                  <p>
                    <strong>Mode:</strong> {maturityMode.toUpperCase()} ·{" "}
                    Max intensity {maxIntensity}/5
                  </p>
                  <p>
                    <strong>Games ({eligibleSelectedGames.length}):</strong>{" "}
                    {eligibleSelectedGames.join(", ")}
                  </p>
                  <p>
                    <strong>Mood Vibe:</strong>{" "}
                    {moodMode === "surprise"
                      ? "Surprise Me (Dynamic Unfiltered Mix)"
                      : `${moodMode === "single" ? "Single" : "Mix"} — ${moods.join(", ")}`}
                  </p>
                  <p>
                    <strong>Rotation:</strong>{" "}
                    {eligibleSelectedGames.length === 1 ? "single" : rotationMode} ·{" "}
                    {roundLimit ? `${roundLimit} rounds` : "Unlimited"}
                  </p>
                </div>

                {selectedPlayerIds.length >= 2 && (
                  <div>
                    <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                      Optionally save this crew as a Reusable Group:
                    </label>
                    <input
                      value={saveAsGroupName}
                      onChange={(e) => setSaveAsGroupName(e.target.value)}
                      placeholder="e.g. Friday Crew (leave blank to skip)"
                      className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-sm min-h-[44px]"
                    />
                  </div>
                )}

                {launchError && (
                  <p className="text-sm text-rose-400 bg-rose-500/10 border border-rose-500/30 rounded-xl p-3">
                    {launchError}
                  </p>
                )}
              </div>
            )}

            {/* Sticky Navigation Bar */}
            <div className="flex items-center justify-between gap-3 pt-4 border-t border-[var(--border-subtle)]">
              <button
                type="button"
                disabled={step === 0}
                onClick={() => setStep((s) => Math.max(0, s - 1))}
                className="min-h-[48px] px-5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] disabled:opacity-40 flex items-center gap-2 text-sm font-medium"
              >
                <ArrowLeft className="h-4 w-4" />
                Back
              </button>

              {step < STEP_TITLES.length - 1 ? (
                <button
                  type="button"
                  disabled={!canProceedFromStep()}
                  onClick={() => setStep((s) => s + 1)}
                  className="min-h-[48px] px-6 rounded-xl bg-violet-600 hover:bg-violet-500 disabled:opacity-40 text-white font-semibold text-sm flex items-center gap-2"
                >
                  Next
                  <ArrowRight className="h-4 w-4" />
                </button>
              ) : (
                <button
                  type="button"
                  disabled={
                    startSessionMutation.isPending ||
                    totalParticipants < 2 ||
                    eligibleSelectedGames.length < 1
                  }
                  onClick={() => startSessionMutation.mutate()}
                  className="min-h-[48px] px-6 rounded-xl bg-gradient-to-r from-violet-600 to-pink-600 hover:from-violet-500 hover:to-pink-500 text-white font-semibold text-sm flex items-center gap-2 shadow-lg shadow-violet-600/25"
                >
                  <Flame className="h-4 w-4" />
                  {startSessionMutation.isPending ? "Starting..." : "Start Session"}
                </button>
              )}
            </div>
          </div>

          {/* Desktop Live Summary Panel */}
          <aside className="rounded-3xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 space-y-4 h-fit">
            <div className="flex items-center gap-2 text-sm font-semibold text-violet-300">
              <Sparkles className="h-4 w-4" />
              Live Session Blueprint
            </div>
            <div className="space-y-2.5 text-xs text-[var(--text-secondary)]">
              <div className="flex justify-between">
                <span>Players</span>
                <span className="text-[var(--text-primary)] font-medium">{totalParticipants}</span>
              </div>
              <div className="flex justify-between">
                <span>Safety Cap</span>
                <span className="text-teal-300 font-medium uppercase">{maxAllowedMaturity}</span>
              </div>
              <div className="flex justify-between">
                <span>Selected Games</span>
                <span className="text-[var(--text-primary)] font-medium">
                  {eligibleSelectedGames.length}
                </span>
              </div>
            </div>
          </aside>
        </div>
      </div>
    </AppShell>
  );
}

export default function SetupPage() {
  return (
    <Suspense fallback={<div className="p-8 text-center">Loading wizard...</div>}>
      <SetupWizardInner />
    </Suspense>
  );
}
