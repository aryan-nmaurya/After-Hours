"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { ArrowLeft, ArrowRight, Check, Play, Plus, X } from "lucide-react";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useMemo, useRef, useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { GameEmblem } from "@/components/games/GameArtwork";
import { Avatar, Button, Chip, IconButton, Notice, Skeleton, cx, fieldClass } from "@/components/ui";
import { MOOD_CATALOGUE } from "@/features/games/pilotPack";
import { listOfflineGameDefinitions } from "@/features/games/registry";
import { gameTheme } from "@/features/games/theme";
import { apiFetch } from "@/lib/api";
import { NATIVE } from "@/lib/platform";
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

const STEP_TITLES = ["Who's playing?", "Pick your games", "Set the vibe"];

const RELATION_CHOICES: [RelationshipType, string][] = [
  ["unspecified", "Not saying"],
  ["friends", "Friends"],
  ["best_friends", "Best friends"],
  ["partners", "Partners"],
  ["spouses", "Married"],
  ["siblings", "Siblings"],
  ["parent_child", "Parent & child"],
  ["colleagues", "Colleagues"],
];

const MATURITY_HINT: Record<MaturityMode, string> = {
  normal: "All ages",
  teen: "13+",
  adult: "18+ verified",
};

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

  const { data: players = [], refetch: refetchPlayers, isFetched: playersLoaded } = useQuery({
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
        if (d.rotationMode) setRotationMode(d.rotationMode as RotationMode);
        if (d.roundLimit !== undefined) setRoundLimit(d.roundLimit as number | null);
        if (d.deviceMode) setDeviceMode(d.deviceMode as DeviceMode);
        if (d.moodMode) setMoodMode(d.moodMode as MoodMode);
        if (Array.isArray(d.moods)) setMoods(d.moods as string[]);
        if (typeof d.maxIntensity === "number") setMaxIntensity(d.maxIntensity);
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
      moodMode,
      moods,
      maxIntensity,
    });
  }, [
    moodMode,
    moods,
    maxIntensity,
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
    // A saved Adult draft must not be clamped before we know who the players are.
    if (selectedPlayerIds.length > 0 && !playersLoaded) return;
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
  }, [maxAllowedMaturity, maturityMode, selectedPlayerIds.length, playersLoaded]);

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
      router.push(`/play?id=${started.id}`);
    },
    onError: (err: Error) => {
      setLaunchError(err.message || "Could not launch session.");
    },
  });

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [step]);

  const readyPlayers = totalParticipants >= 2;
  const canStart = readyPlayers && eligibleSelectedGames.length >= 1;
  const canAdvance = step === 0 ? readyPlayers : eligibleSelectedGames.length >= 1;

  const togglePlayer = (id: string) =>
    setSelectedPlayerIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));

  const addGuest = () => {
    if (!newGuestName.trim()) return;
    setGuestNames((prev) => [...prev, newGuestName.trim()]);
    setNewGuestName("");
  };

  const pickMaturity = (mode: MaturityMode) => {
    setMaturityMode(mode);
    if (mode !== "adult") {
      setMoods((prev) => {
        const cleaned = prev.filter((x) => x !== "spicy");
        return cleaned.length ? cleaned : ["funny"];
      });
    }
  };

  const pickMoodMode = (mode: MoodMode) => {
    setMoodMode(mode);
    if (mode === "single" && moods.length > 1) setMoods([moods[0]]);
    else if (mode === "mix" && moods.length === 0) setMoods(["funny", "reckless"]);
  };

  const pickMood = (id: string) => {
    if (moodMode === "single") return setMoods([id]);
    setMoods((prev) => (prev.includes(id) ? (prev.length > 1 ? prev.filter((x) => x !== id) : prev) : [...prev, id]));
  };

  const names = [...selectedProfiles.map((p) => p.display_name), ...guestNames];
  const moodSummary =
    moodMode === "surprise" ? "Surprise me" : moods.map((m) => MOOD_CATALOGUE.find((x) => x.id === m)?.label ?? m).join(", ");

  return (
    <AppShell>
      <div className="mx-auto max-w-2xl space-y-6">
        <header>
          <div className="mb-3 flex gap-1.5">
            {STEP_TITLES.map((title, i) => (
              <button
                key={title}
                type="button"
                aria-label={title}
                aria-current={i === step ? "step" : undefined}
                disabled={i > step}
                onClick={() => setStep(i)}
                className="flex h-6 flex-1 items-center"
              >
                <span className={cx("h-2 w-full rounded-full", i <= step ? "bg-brand" : "bg-raised")} />
              </button>
            ))}
          </div>
          <h1 className="text-4xl font-extrabold">{STEP_TITLES[step]}</h1>
        </header>

        {step === 0 && (
          <div className="space-y-6">
            {!playersLoaded && <Skeleton className="h-24" />}
            {players.length > 0 && (
              <div className="flex flex-wrap gap-3">
                {players.map((p) => {
                  const on = selectedPlayerIds.includes(p.id);
                  return (
                    <button
                      key={p.id}
                      type="button"
                      aria-pressed={on}
                      aria-label={`${p.display_name} (${p.age_band})`}
                      onClick={() => togglePlayer(p.id)}
                      className={cx("tap relative flex w-20 flex-col items-center gap-1 rounded-3xl py-3", on ? "bg-raised" : "opacity-60")}
                    >
                      <Avatar name={p.display_name} size={48} />
                      <span className="w-full truncate px-1 text-sm font-bold">{p.display_name}</span>
                      {on && (
                        <span className="absolute right-1 top-1 flex h-5 w-5 items-center justify-center rounded-full bg-brand text-onbrand">
                          <Check className="h-3.5 w-3.5" aria-hidden />
                        </span>
                      )}
                    </button>
                  );
                })}
              </div>
            )}

            {guestNames.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {guestNames.map((g, i) => (
                  <span key={`${g}-${i}`} className="flex items-center gap-2 rounded-full bg-raised p-1 font-bold">
                    <Avatar name={g} size={32} />
                    {g} <span className="text-xs text-soft">guest</span>
                    <IconButton variant="ghost" label={`Remove ${g}`} onClick={() => setGuestNames((prev) => prev.filter((_, idx) => idx !== i))}>
                      <X className="h-4 w-4" />
                    </IconButton>
                  </span>
                ))}
              </div>
            )}

            <div className="space-y-3 rounded-3xl bg-surface p-4">
              <form
                className="space-y-3"
                onSubmit={(e) => {
                  e.preventDefault();
                  if (quickPlayerName.trim() && !addQuickPlayer.isPending) addQuickPlayer.mutate();
                }}
              >
                <h2 className="text-lg font-bold">Add someone</h2>
                <div className="grid grid-cols-[1fr_10rem] gap-2">
                  <input aria-label="Name" value={quickPlayerName} onChange={(e) => setQuickPlayerName(e.target.value)} placeholder="Name" className={cx(fieldClass, "min-w-0")} />
                  <input aria-label="Age" type="number" inputMode="numeric" min={5} max={120} value={quickPlayerAge} onChange={(e) => setQuickPlayerAge(e.target.value)} placeholder="Age (optional)" className={cx(fieldClass, "min-w-0")} />
                </div>
                {quickPlayerAge && Number(quickPlayerAge) >= 18 && (
                  <label className="flex min-h-11 cursor-pointer items-center gap-3 text-sm font-semibold">
                    <input type="checkbox" checked={quickAdultVerified} onChange={(e) => setQuickAdultVerified(e.target.checked)} className="h-5 w-5 accent-[var(--brand)]" />
                    Confirm 18+ Adult Mode opt-in for this player
                  </label>
                )}
                <Button type="submit" variant="secondary" className="w-full" disabled={!quickPlayerName.trim() || addQuickPlayer.isPending}>
                  <Plus className="h-4 w-4" aria-hidden /> Add Player
                </Button>
                {addQuickPlayer.isError && <Notice>{(addQuickPlayer.error as Error).message}</Notice>}
              </form>
              <form
                className="flex gap-2"
                onSubmit={(e) => {
                  e.preventDefault();
                  addGuest();
                }}
              >
                <input aria-label="Guest name" value={newGuestName} onChange={(e) => setNewGuestName(e.target.value)} placeholder="Guest name" className={cx(fieldClass, "min-w-0")} />
                <Button type="submit" variant="ghost">
                  Add Guest
                </Button>
              </form>
              <p className="text-xs text-soft">Guests keep the game family-friendly.</p>
            </div>

            {missingPairs.length > 0 && (
              <section className="space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 className="text-lg font-bold">How do you know each other?</h2>
                  <Button variant="ghost" onClick={() => setPairDrafts(Object.fromEntries(missingPairs.map((p) => [p.key, "friends" as RelationshipType])))}>
                    All friends
                  </Button>
                </div>
                <p className="text-sm text-soft">Optional. Couple and family cards only appear when you tell us.</p>
                {missingPairs.map((pair) => (
                  <label key={pair.key} className="flex items-center justify-between gap-3 rounded-2xl bg-surface py-2 pl-4 pr-2">
                    <span className="min-w-0 truncate font-bold">
                      {pair.a.display_name} &amp; {pair.b.display_name}
                    </span>
                    <select
                      value={pairDrafts[pair.key] || "unspecified"}
                      onChange={(e) => setPairDrafts((prev) => ({ ...prev, [pair.key]: e.target.value as RelationshipType }))}
                      className="min-h-11 rounded-xl bg-raised px-3 text-sm font-semibold"
                    >
                      {RELATION_CHOICES.map(([value, text]) => (
                        <option key={value} value={value}>
                          {text}
                        </option>
                      ))}
                    </select>
                  </label>
                ))}
              </section>
            )}
          </div>
        )}

        {step === 1 && (
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
            {games.map((g) => {
              const ineligible = totalParticipants < g.min_players;
              const on = selectedGames.includes(g.slug) && !ineligible;
              return (
                <button
                  key={g.slug}
                  type="button"
                  disabled={ineligible}
                  aria-pressed={on}
                  onClick={() => setSelectedGames((prev) => (prev.includes(g.slug) ? prev.filter((x) => x !== g.slug) : [...prev, g.slug]))}
                  className={cx("tap relative flex min-h-36 flex-col items-start justify-between gap-2 rounded-3xl p-4 text-left disabled:opacity-40", on ? "bg-raised ring-4 ring-brand" : "bg-surface")}
                >
                  <GameEmblem slug={g.slug} />
                  <span>
                    <span className="block font-extrabold leading-tight">{g.name}</span>
                    <span className="text-xs font-semibold text-soft">{ineligible ? `Needs ${g.min_players}+ players` : gameTheme(g.slug).hook}</span>
                  </span>
                  {on && <Check className="absolute right-3 top-3 h-6 w-6 text-brand" aria-hidden />}
                </button>
              );
            })}
          </div>
        )}

        {step === 2 && (
          <div className="space-y-7">
            <section className="space-y-2">
              <h2 className="text-lg font-bold">Who is it for?</h2>
              <div className="grid grid-cols-3 gap-2">
                {(["normal", "teen", "adult"] as MaturityMode[]).map((mode) => {
                  const order: MaturityMode[] = ["normal", "teen", "adult"];
                  const locked = order.indexOf(mode) > order.indexOf(maxAllowedMaturity);
                  return (
                    <button
                      key={mode}
                      type="button"
                      disabled={locked}
                      aria-pressed={maturityMode === mode}
                      onClick={() => pickMaturity(mode)}
                      className={cx("tap min-h-20 rounded-3xl px-2 disabled:opacity-35", maturityMode === mode ? "bg-ink text-bg" : "bg-raised")}
                    >
                      <span className="block text-lg font-extrabold capitalize">{mode}</span>
                      <span className="text-xs font-semibold opacity-80">{MATURITY_HINT[mode]}</span>
                    </button>
                  );
                })}
              </div>
              {maxAllowedMaturity !== "adult" && (
                <p className="text-sm font-semibold text-sun">
                  This group can play up to {maxAllowedMaturity}: {guestNames.length > 0 ? "there is a guest" : "someone is younger or hasn't confirmed 18+"}.
                </p>
              )}
            </section>

            <section className="space-y-3">
              <h2 className="text-lg font-bold">Mood</h2>
              <div className="grid grid-cols-3 gap-2">
                {([["single", "Single Mood"], ["mix", "Mix Moods"], ["surprise", "Surprise Me"]] as [MoodMode, string][]).map(([id, text]) => (
                  <Chip key={id} selected={moodMode === id} onClick={() => pickMoodMode(id)} className="justify-center !px-2">
                    {text}
                  </Chip>
                ))}
              </div>
              {moodMode === "surprise" ? (
                <p className="text-sm text-soft">Every mood your group is allowed, in a random order.</p>
              ) : (
                <div className="flex flex-wrap gap-2">
                  {MOOD_CATALOGUE.map((m) => {
                    const locked = m.adultOnly && maturityMode !== "adult";
                    return (
                      <Chip key={m.id} selected={moods.includes(m.id) && !locked} disabled={locked} title={m.tagline} onClick={() => pickMood(m.id)}>
                        {m.label}
                      </Chip>
                    );
                  })}
                </div>
              )}
            </section>

            <details className="rounded-3xl bg-surface p-4">
              <summary className="min-h-8 cursor-pointer text-lg font-bold">More options</summary>
              <div className="mt-4 space-y-5">
                <label className="block font-bold">
                  Intensity: {maxIntensity} of 5
                  <input type="range" min={1} max={5} value={maxIntensity} onChange={(e) => setMaxIntensity(Number(e.target.value))} className="mt-2 w-full accent-[var(--brand)]" />
                </label>
                <div>
                  <p className="mb-2 font-bold">Rounds</p>
                  <div className="flex flex-wrap gap-2">
                    {[5, 10, 15, 25, null].map((cap) => (
                      <Chip key={String(cap)} selected={roundLimit === cap} onClick={() => setRoundLimit(cap)}>
                        {cap ?? "No limit"}
                      </Chip>
                    ))}
                  </div>
                </div>
                {eligibleSelectedGames.length > 1 && (
                  <div>
                    <p className="mb-2 font-bold">Game order</p>
                    <div className="flex flex-wrap gap-2">
                      {([["random", "Shuffle"], ["sequential", "In order"], ["weighted", "Favour fresh ones"]] as [RotationMode, string][]).map(([id, text]) => (
                        <Chip key={id} selected={rotationMode === id} onClick={() => setRotationMode(id)}>
                          {text}
                        </Chip>
                      ))}
                    </div>
                  </div>
                )}
                {!NATIVE && (
<div>
                  <p className="mb-2 font-bold">Screens</p>
                  <div className="flex flex-wrap gap-2">
                    {([["pass_the_phone", "One phone"], ["multi_device", "Everyone's phones"], ["tv_display", "With a TV"]] as [DeviceMode, string][]).map(([id, text]) => (
                      <Chip key={id} selected={deviceMode === id} onClick={() => setDeviceMode(id)}>
                        {text}
                      </Chip>
                    ))}
                  </div>
                </div>
)}
                {selectedPlayerIds.length >= 2 && (
                  <label className="block font-bold">
                    Save this group as
                    <input value={saveAsGroupName} onChange={(e) => setSaveAsGroupName(e.target.value)} placeholder="Friday Crew (optional)" className={cx(fieldClass, "mt-2")} />
                  </label>
                )}
              </div>
            </details>

            <p data-testid="setup-summary" className="text-center text-sm font-semibold text-soft">
              <span className="capitalize">{maturityMode}</span> · {moodSummary} · {eligibleSelectedGames.map((g) => gameTheme(g).name).join(", ")} · {names.join(", ")}
            </p>
          </div>
        )}

        {launchError && <Notice>{launchError}</Notice>}

        <div className="sticky bottom-20 z-20 flex gap-2 md:bottom-4">
          {step > 0 && (
            <Button variant="secondary" size="lg" aria-label="Back" onClick={() => setStep((s) => s - 1)}>
              <ArrowLeft className="h-5 w-5" aria-hidden />
            </Button>
          )}
          {step < 2 && (
            <Button variant={step === 0 ? "primary" : "secondary"} size="lg" className="flex-1" disabled={!canAdvance} onClick={() => setStep((s) => s + 1)}>
              Next <ArrowRight className="h-5 w-5" aria-hidden />
            </Button>
          )}
          {step > 0 && (
            <Button size="lg" className="flex-1" disabled={!canStart || startSessionMutation.isPending} onClick={() => startSessionMutation.mutate()}>
              <Play className="h-5 w-5 fill-current" aria-hidden />
              {startSessionMutation.isPending ? "Dealing…" : "Start Session"}
            </Button>
          )}
        </div>
      </div>
    </AppShell>
  );
}

export default function SetupPage() {
  return (
    <Suspense fallback={<Skeleton className="m-6 h-64" />}>
      <SetupWizardInner />
    </Suspense>
  );
}
