"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Check,
  ChevronLeft,
  ChevronRight,
  Edit3,
  History,
  PlayCircle,
  Search,
  X,
} from "lucide-react";
import { useEffect, useState } from "react";
import { SavedGroup } from "@/lib/types";
import { apiFetch } from "@/lib/api";

export interface ReviewTemplate {
  id: string;
  canonical_key: string;
  game_id: string;
  prompt_kind: string;
  maturity_bucket: string;
  intensity: number;
  targeting_type?: string;
  coordination_mode?: string;
  timer_hint_seconds?: number | null;
  cvc_meta?: {
    couple_a_label?: string;
    couple_b_label?: string;
    matchup_label?: string;
    instructions?: string;
    scoring_rule?: string;
    tie_breaker?: string;
  } | null;
  provenance: string;
  review_status?: string;
  lifecycle_state?: string;
  quality_score?: number | null;
  concept_family?: string;
  primary_mood?: string;
  localizations: Record<string, string>;
  options?: Record<string, string[]>;
  consent_notice?: string;
}

interface ReviewHistoryResponse {
  id: string;
  canonical_key: string;
  review_status: string;
  lifecycle_state: string;
  reviews: {
    id: string;
    decision: string;
    notes: string;
    reviewer: string;
    created_at: string;
  }[];
}

interface PlaytestPoolResponse {
  mode: string;
  total_matching?: number;
  items: ReviewTemplate[];
}

const GAMES = [
  "truth_or_dare",
  "never_have_i_ever",
  "most_likely_to",
  "would_you_rather",
  "this_or_that",
  "rapid_fire",
  "five_second_rule",
  "hot_seat",
  "wrong_answers_only",
  "finish_the_sentence",
  "two_truths_and_a_lie",
  "friendship_test",
];

const MOODS = [
  "funny",
  "savage",
  "awkward",
  "reckless",
  "chaotic",
  "mysterious",
  "romantic",
  "spicy",
  "deep",
  "wholesome",
  "nostalgic",
  "icebreaker",
  "competitive",
];

export function DraftReviewStudio() {
  const qc = useQueryClient();
  const [statusFilter, setStatusFilter] = useState("draft");
  const [gameFilter, setGameFilter] = useState("");
  const [moodFilter, setMoodFilter] = useState("");
  const [bucketFilter, setBucketFilter] = useState("");
  const [intensityFilter, setIntensityFilter] = useState("");
  const [searchQ, setSearchQ] = useState("");

  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [batchNotes, setBatchNotes] = useState("");
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editEn, setEditEn] = useState("");
  const [editNotes, setEditNotes] = useState("");
  const [historyId, setHistoryId] = useState<string | null>(null);
  const [playtestOpen, setPlaytestOpen] = useState(false);
  const [playtestIdx, setPlaytestIdx] = useState(0);
  const [playtestGroup, setPlaytestGroup] = useState("");
  const [timerEnd, setTimerEnd] = useState<number | null>(null);
  const [secondsLeft, setSecondsLeft] = useState(0);
  useEffect(() => {
    if (timerEnd === null) return;
    const timer = window.setInterval(() => {
      const remaining = Math.max(0, Math.ceil((timerEnd - Date.now()) / 1000));
      setSecondsLeft(remaining);
      if (!remaining) window.clearInterval(timer);
    }, 200);
    return () => window.clearInterval(timer);
  }, [timerEnd]);
  const [feedbackBanner, setFeedbackBanner] = useState<string | null>(null);

  const queryParams = new URLSearchParams();
  queryParams.set("status", statusFilter);
  if (gameFilter) queryParams.set("game_id", gameFilter);
  if (moodFilter) queryParams.set("primary_mood", moodFilter);
  if (bucketFilter) queryParams.set("maturity_bucket", bucketFilter);
  if (intensityFilter) queryParams.set("intensity", intensityFilter);
  if (searchQ.trim()) queryParams.set("q", searchQ.trim());
  queryParams.set("limit", "60");

  const { data: templates = [], isFetching } = useQuery({
    queryKey: [
      "admin-drafts",
      statusFilter,
      gameFilter,
      moodFilter,
      bucketFilter,
      intensityFilter,
      searchQ,
    ],
    queryFn: () => apiFetch<ReviewTemplate[]>(`/admin/templates/?${queryParams.toString()}`),
  });

  const { data: historyData } = useQuery({
    queryKey: ["admin-template-history", historyId],
    queryFn: () => apiFetch<ReviewHistoryResponse>(`/admin/templates/${historyId}/history/`),
    enabled: Boolean(historyId),
  });

  const { data: savedGroups = [], isError: groupsError } = useQuery({
    queryKey: ["draft-playtest-groups"],
    queryFn: () => apiFetch<SavedGroup[]>("/groups/"),
    enabled: playtestOpen,
  });
  const playtestParams = new URLSearchParams();
  if (playtestGroup) playtestParams.set("group_id", playtestGroup);
  if (gameFilter) playtestParams.set("game_id", gameFilter);
  if (moodFilter) playtestParams.set("primary_mood", moodFilter);
  if (bucketFilter) playtestParams.set("maturity_bucket", bucketFilter);
  if (intensityFilter) playtestParams.set("intensity", intensityFilter);
  playtestParams.set("limit", "30");

  const { data: playtestPool, refetch: refetchPlaytest, isPending: playtestLoading, error: playtestError } = useQuery({
    queryKey: ["admin-draft-playtest", playtestGroup, gameFilter, moodFilter, bucketFilter, intensityFilter],
    queryFn: () =>
      apiFetch<PlaytestPoolResponse>(`/admin/templates/playtest/?${playtestParams.toString()}`),
    enabled: playtestOpen,
    staleTime: Infinity,
  });

  const invalidateAll = () => {
    qc.invalidateQueries({ queryKey: ["admin-coverage"] });
    qc.invalidateQueries({ queryKey: ["admin-drafts"] });
    qc.invalidateQueries({ queryKey: ["admin-template-history"] });
    qc.invalidateQueries({ queryKey: ["admin-draft-playtest"] });
  };

  const reviewMutation = useMutation({
    mutationFn: (payload: {
      id: string;
      decision: "approved" | "rejected" | "rewrite";
      notes?: string;
      en?: string;
    }) =>
      apiFetch(`/admin/templates/${payload.id}/review/`, {
        method: "POST",
        body: JSON.stringify({
          decision: payload.decision,
          notes: payload.notes || "",
          ...(payload.en !== undefined ? { en: payload.en } : {}),
        }),
      }),
    onSuccess: (_res, vars) => {
      setEditingId(null);
      setFeedbackBanner(`Updated ${vars.decision} successfully.`);
      invalidateAll();
    },
    onError: (err: Error) => setFeedbackBanner(`Action failed: ${err.message}`),
  });

  const batchMutation = useMutation({
    mutationFn: (decision: "approved" | "rejected" | "rewrite") =>
      apiFetch<{ updated_count: number }>("/admin/templates/batch-review/", {
        method: "POST",
        body: JSON.stringify({
          template_ids: selectedIds,
          decision,
          notes: batchNotes,
        }),
      }),
    onSuccess: (res, decision) => {
      setFeedbackBanner(`Batch ${decision}: ${res.updated_count} templates updated.`);
      setSelectedIds([]);
      setBatchNotes("");
      invalidateAll();
    },
    onError: (err: Error) => setFeedbackBanner(`Batch failed: ${err.message}`),
  });

  const toggleSelected = (id: string) => {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const playtestFeedback = useMutation({
    mutationFn: ({ id, answers }: { id: string; answers: Record<string, boolean> }) =>
      apiFetch("/playtesting/feedback/", {
        method: "POST",
        body: JSON.stringify({ template_id: id, entertainment_answers: answers }),
      }),
  });
  const playtestQuestions = {
    entertaining: "Was it entertaining?",
    memorable_reaction: "Did it create a memorable reaction?",
    interaction: "Did it get players interacting?",
    predictable: "Was it predictable?",
    confusing: "Was it confusing?",
    similar_again: "Would you play a similar card again?",
  };

  const activePlaytestItem = playtestPool?.items?.[playtestIdx] || null;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="font-bold text-lg">
            Restricted Content-Review &amp; Draft Playtest Studio ({templates.length})
          </h2>
          <p className="text-xs text-[var(--text-secondary)]">
            Staff/reviewer only. Draft templates never appear in ordinary player sessions until
            explicitly approved.
          </p>
        </div>
        <button
          type="button"
          onClick={() => {
            setPlaytestIdx(0);
            setPlaytestOpen(true);
            setTimerEnd(null);
          }}
          className="min-h-[42px] px-4 rounded-xl bg-gradient-to-r from-violet-600 to-pink-600 text-white text-xs sm:text-sm font-semibold flex items-center gap-2"
        >
          <PlayCircle className="h-4 w-4" />
          Open Draft Playtest Deck
        </button>
      </div>

      {feedbackBanner && (
        <div className="rounded-xl border border-teal-500/40 bg-teal-500/10 px-4 py-2 text-xs text-teal-200 flex items-center justify-between">
          <span>{feedbackBanner}</span>
          <button type="button" onClick={() => setFeedbackBanner(null)} className="text-teal-300">
            <X className="h-3.5 w-3.5" />
          </button>
        </div>
      )}

      {/* Filter Bar */}
      <div className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-4 grid grid-cols-2 sm:grid-cols-6 gap-2 text-xs">
        <select
          aria-label="Filter status"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-2 min-h-[40px]"
        >
          <option value="draft">Draft</option>
          <option value="in_review">Needs Rewrite / In Review</option>
          <option value="approved">Approved</option>
          <option value="rejected">Rejected</option>
          <option value="all">All Statuses</option>
        </select>

        <select
          aria-label="Filter game"
          value={gameFilter}
          onChange={(e) => setGameFilter(e.target.value)}
          className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-2 min-h-[40px]"
        >
          <option value="">All Games</option>
          {GAMES.map((g) => (
            <option key={g} value={g}>
              {g.replaceAll("_", " ")}
            </option>
          ))}
        </select>

        <select
          aria-label="Filter mood"
          value={moodFilter}
          onChange={(e) => setMoodFilter(e.target.value)}
          className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-2 min-h-[40px]"
        >
          <option value="">All Moods</option>
          {MOODS.map((m) => (
            <option key={m} value={m}>
              {m}
            </option>
          ))}
        </select>

        <select
          aria-label="Filter age category"
          value={bucketFilter}
          onChange={(e) => setBucketFilter(e.target.value)}
          className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-2 min-h-[40px]"
        >
          <option value="">All Ages</option>
          <option value="normal">Normal</option>
          <option value="teen">Teen</option>
          <option value="adult">Adult (18+)</option>
        </select>

        <select
          aria-label="Filter intensity"
          value={intensityFilter}
          onChange={(e) => setIntensityFilter(e.target.value)}
          className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-2 min-h-[40px]"
        >
          <option value="">All Intensity</option>
          {[1, 2, 3, 4, 5].map((lv) => (
            <option key={lv} value={String(lv)}>
              Intensity {lv}
            </option>
          ))}
        </select>

        <div className="relative flex items-center">
          <Search className="h-3.5 w-3.5 text-[var(--text-secondary)] absolute left-2.5" />
          <input
            value={searchQ}
            onChange={(e) => setSearchQ(e.target.value)}
            placeholder="Search key/text..."
            className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] pl-8 pr-2.5 py-2 min-h-[40px]"
          />
        </div>
      </div>

      {/* Batch Review Toolbar */}
      {selectedIds.length > 0 && (
        <div className="rounded-2xl border border-violet-500/40 bg-violet-500/10 p-3 flex flex-wrap items-center gap-2 text-xs">
          <span className="font-semibold text-violet-200">{selectedIds.length} selected</span>
          <input
            value={batchNotes}
            onChange={(e) => setBatchNotes(e.target.value)}
            placeholder="Shared reviewer note..."
            className="flex-1 min-w-[160px] rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-1.5"
          />
          <button
            type="button"
            onClick={() => batchMutation.mutate("approved")}
            className="min-h-[34px] px-3 rounded-lg bg-teal-600 text-white font-semibold"
          >
            Approve Batch
          </button>
          <button
            type="button"
            onClick={() => batchMutation.mutate("rewrite")}
            className="min-h-[34px] px-3 rounded-lg bg-amber-600 text-white font-semibold"
          >
            Mark Rewrite
          </button>
          <button
            type="button"
            onClick={() => batchMutation.mutate("rejected")}
            className="min-h-[34px] px-3 rounded-lg bg-rose-600 text-white font-semibold"
          >
            Reject Batch
          </button>
          <button
            type="button"
            onClick={() => setSelectedIds([])}
            className="min-h-[34px] px-2 text-[var(--text-secondary)]"
          >
            Clear
          </button>
        </div>
      )}

      {/* Isolated Draft Playtest Modal */}
      {playtestOpen && (
        <div className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4">
          <div role="dialog" aria-modal="true" aria-label="Draft playtest" className="max-h-[calc(100dvh-2rem)] w-full max-w-2xl overflow-y-auto rounded-3xl border border-violet-500/40 bg-[var(--bg-surface)] p-6 space-y-5">
            <div className="flex items-center justify-between gap-2">
              <div>
                <p className="text-[11px] uppercase tracking-wider font-bold text-amber-300">
                  Restricted Draft Playtest · Hidden from Production Users
                </p>
                <p className="text-xs text-[var(--text-secondary)]">
                  Card {playtestPool?.items?.length ? playtestIdx + 1 : 0} of{" "}
                  {playtestPool?.items?.length || 0}
                </p>
              </div>
              <button
                type="button"
                aria-label="Close draft playtest"
                onClick={() => { setTimerEnd(null); setPlaytestOpen(false); }}
                className="min-h-[38px] min-w-[38px] rounded-xl border border-[var(--border-subtle)] flex items-center justify-center"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="my-3 flex flex-wrap items-center gap-3">
              <label className="flex items-center gap-2 text-sm">
                Playtest group
                <select
                  value={playtestGroup}
                  onChange={(event) => {
                    setPlaytestGroup(event.target.value);
                    setPlaytestIdx(0);
                    setTimerEnd(null);
                  }}
                  className="rounded-lg border bg-[var(--bg-surface)] p-2"
                >
                  <option value="">Editorial preview</option>
                  {savedGroups.map((group) => <option key={group.id} value={group.id}>{group.name}</option>)}
                </select>
              </label>
              <button type="button" className="rounded-lg border px-3 py-2 text-sm" onClick={() => {
                setPlaytestIdx(0);
                setTimerEnd(null);
                void refetchPlaytest();
              }}>Deal a new deck</button>
            </div>
            {groupsError && <p role="alert" className="text-sm">Could not load saved groups.</p>}
            <p className="mb-3 text-sm text-[var(--text-secondary)]">
              {playtestGroup
                ? "Confirm everyone present matches this group. Read the card aloud, get consent when prompted, and skip freely."
                : "Choose a saved group to deal cards that fit the people at the table."}
            </p>
            {activePlaytestItem ? (
              <div className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-5 space-y-4">
                <div className="flex flex-wrap gap-1.5 text-[11px]">
                  <span className="px-2.5 py-0.5 rounded-full bg-violet-500/20 text-violet-200 font-semibold">
                    {activePlaytestItem.game_id}
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full bg-amber-500/20 text-amber-200">
                    {activePlaytestItem.primary_mood}
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full bg-pink-500/20 text-pink-200 uppercase">
                    {activePlaytestItem.maturity_bucket} · I{activePlaytestItem.intensity}
                  </span>
                  {activePlaytestItem.coordination_mode === "table_coordinated" && (
                    <span className="px-2.5 py-0.5 rounded-full bg-indigo-500/20 text-indigo-200">
                      Table Coordinated
                    </span>
                  )}
                </div>

                {activePlaytestItem.cvc_meta?.couple_a_label && (
                  <div className="flex flex-wrap items-center gap-2 text-xs font-semibold">
                    <span className="px-2.5 py-1 rounded-full bg-pink-500/20 text-pink-100">
                      {activePlaytestItem.cvc_meta.couple_a_label}
                    </span>
                    <span className="text-amber-300 font-black">VS</span>
                    <span className="px-2.5 py-1 rounded-full bg-violet-500/20 text-violet-100">
                      {activePlaytestItem.cvc_meta.couple_b_label}
                    </span>
                  </div>
                )}

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div className="rounded-xl bg-[var(--bg-surface)] p-3 space-y-1">
                    <p className="text-[10px] uppercase font-bold text-teal-300">English</p>
                    <p className="text-sm font-medium">
                      {activePlaytestItem.cvc_meta?.instructions ||
                        activePlaytestItem.localizations.en}
                    </p>
                  </div>
                </div>

                {activePlaytestItem.options?.en?.length ? (
                  <ul className="list-disc space-y-1 pl-6 text-sm">
                    {activePlaytestItem.options.en.map((option, index) => <li key={index}>{option}</li>)}
                  </ul>
                ) : null}
                {activePlaytestItem.consent_notice && (
                  <p className="text-sm text-amber-300">{activePlaytestItem.consent_notice}</p>
                )}
                {activePlaytestItem.timer_hint_seconds && (
                  <div className="flex items-center gap-3 text-sm">
                    <button type="button" className="rounded-lg border px-3 py-2" onClick={() => {
                      const duration = activePlaytestItem.timer_hint_seconds || 0;
                      setSecondsLeft(duration);
                      setTimerEnd(Date.now() + duration * 1000);
                    }}>
                      Start {activePlaytestItem.timer_hint_seconds}s timer
                    </button>
                    {timerEnd !== null && <span role="timer">{secondsLeft ? `${secondsLeft}s` : "Time is up"}</span>}
                  </div>
                )}
                <details className="rounded-xl bg-[var(--bg-surface)] p-3">
                  <summary className="cursor-pointer text-sm font-semibold">Optional playtest feedback</summary>
                  <form
                    key={activePlaytestItem.id}
                    className="mt-3 grid gap-2"
                    onSubmit={(event) => {
                      event.preventDefault();
                      const form = event.currentTarget;
                      const answers = Object.fromEntries(
                        Array.from(new FormData(form), ([name, value]) => [name, value === "yes"]),
                      );
                      if (Object.keys(answers).length) {
                        playtestFeedback.mutate({ id: activePlaytestItem.id, answers }, {
                          onSuccess: () => {
                            form.reset();
                            void qc.invalidateQueries({ queryKey: ["admin-quality-overview"] });
                          },
                        });
                      }
                    }}
                  >
                    {Object.entries(playtestQuestions).map(([name, question]) => (
                      <fieldset key={name} className="flex flex-wrap gap-3 text-sm">
                        <legend>{question}</legend>
                        <label><input type="radio" name={name} value="yes" /> Yes</label>
                        <label><input type="radio" name={name} value="no" /> No</label>
                      </fieldset>
                    ))}
                    <button type="submit" disabled={playtestFeedback.isPending} className="w-fit rounded-lg border px-3 py-2 text-sm">
                      Send feedback
                    </button>
                    {playtestFeedback.variables?.id === activePlaytestItem.id && (
                      <p role="status" className="text-sm">
                        {playtestFeedback.isSuccess ? "Feedback saved." : playtestFeedback.isError ? "Could not save feedback. Try again." : ""}
                      </p>
                    )}
                  </form>
                </details>

                {(activePlaytestItem.cvc_meta?.scoring_rule ||
                  activePlaytestItem.cvc_meta?.tie_breaker) && (
                  <div className="flex flex-wrap gap-2 text-[11px]">
                    {activePlaytestItem.cvc_meta.scoring_rule && (
                      <span className="px-2.5 py-1 rounded-lg bg-teal-500/15 text-teal-200">
                        Scoring: {activePlaytestItem.cvc_meta.scoring_rule}
                      </span>
                    )}
                    {activePlaytestItem.cvc_meta.tie_breaker && (
                      <span className="px-2.5 py-1 rounded-lg bg-amber-500/15 text-amber-200">
                        Tie-Breaker: {activePlaytestItem.cvc_meta.tie_breaker}
                      </span>
                    )}
                  </div>
                )}

                <div className="flex flex-wrap items-center justify-between gap-2 pt-2">
                  <div className="flex gap-2">
                    <button
                      type="button"
                      disabled={playtestIdx <= 0}
                      onClick={() => { setTimerEnd(null); setPlaytestIdx((i) => Math.max(0, i - 1)); }}
                      className="min-h-[40px] px-3 rounded-xl border border-[var(--border-subtle)] disabled:opacity-40 flex items-center gap-1 text-xs"
                    >
                      <ChevronLeft className="h-4 w-4" /> Prev
                    </button>
                    <button
                      type="button"
                      disabled={
                        !playtestPool?.items || playtestIdx >= playtestPool.items.length - 1
                      }
                      onClick={() => {
                        setTimerEnd(null);
                        setPlaytestIdx((i) => Math.min((playtestPool?.items?.length || 1) - 1, i + 1));
                      }}
                      className="min-h-[40px] px-3 rounded-xl border border-[var(--border-subtle)] disabled:opacity-40 flex items-center gap-1 text-xs"
                    >
                      {playtestGroup ? "Next or skip" : "Next"} <ChevronRight className="h-4 w-4" />
                    </button>
                  </div>
                  {!playtestGroup && (
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() =>
                        reviewMutation.mutate({
                          id: activePlaytestItem.id,
                          decision: "approved",
                          notes: "Approved during isolated draft playtest",
                        })
                      }
                      className="min-h-[40px] px-3 rounded-xl bg-teal-600 text-white text-xs font-semibold"
                    >
                      Approve
                    </button>
                    <button
                      type="button"
                      onClick={() =>
                        reviewMutation.mutate({
                          id: activePlaytestItem.id,
                          decision: "rewrite",
                          notes: "Flagged for rewrite during playtest",
                        })
                      }
                      className="min-h-[40px] px-3 rounded-xl bg-amber-600 text-white text-xs font-semibold"
                    >
                      Rewrite
                    </button>
                    <button
                      type="button"
                      onClick={() =>
                        reviewMutation.mutate({
                          id: activePlaytestItem.id,
                          decision: "rejected",
                          notes: "Rejected during isolated draft playtest",
                        })
                      }
                      className="min-h-[40px] px-3 rounded-xl bg-rose-600 text-white text-xs font-semibold"
                    >
                      Reject
                    </button>
                  </div>
                  )}
                </div>
              </div>
            ) : (
              <p role="status" className="text-sm text-[var(--text-secondary)]">
                {playtestLoading ? "Dealing cards…" : playtestError ? playtestError.message : "No draft cards match this group and the selected filters."}
              </p>
            )}
          </div>
        </div>
      )}

      {/* Template Cards — English cards */}
      {isFetching && templates.length === 0 ? (
        <p className="text-sm text-[var(--text-secondary)]">Loading review queue...</p>
      ) : (
        <div className="space-y-3">
          {templates.map((d) => {
            const isEditing = editingId === d.id;
            const isHistoryOpen = historyId === d.id;
            return (
              <div
                key={d.id}
                className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-4 space-y-3"
              >
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                  <div className="flex items-center gap-2 flex-wrap">
                    <input
                      type="checkbox"
                      aria-label={`Select ${d.canonical_key}`}
                      checked={selectedIds.includes(d.id)}
                      onChange={() => toggleSelected(d.id)}
                      className="h-4 w-4 accent-violet-500"
                    />
                    <span className="font-mono text-[11px] text-violet-300">
                      {d.canonical_key}
                    </span>
                    <span className="text-[var(--text-secondary)]">
                      {d.game_id} · {d.prompt_kind} · {d.maturity_bucket.toUpperCase()} · I
                      {d.intensity}
                      {d.primary_mood ? ` · ${d.primary_mood}` : ""}
                      {d.targeting_type ? ` · ${d.targeting_type}` : ""}
                      {d.coordination_mode === "table_coordinated" ? " · table_coord" : ""}
                      {d.timer_hint_seconds ? ` · ${d.timer_hint_seconds}s` : ""}
                    </span>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    <button
                      type="button"
                      onClick={() => {
                        if (isEditing) {
                          setEditingId(null);
                        } else {
                          setEditingId(d.id);
                          setEditEn(d.localizations.en || "");
                          setEditNotes("");
                        }
                      }}
                      className="min-h-[34px] px-2.5 rounded-lg border border-amber-500/40 bg-amber-500/10 text-amber-200 font-semibold flex items-center gap-1"
                    >
                      <Edit3 className="h-3.5 w-3.5" /> Rewrite
                    </button>
                    <button
                      type="button"
                      onClick={() => setHistoryId(isHistoryOpen ? null : d.id)}
                      className="min-h-[34px] px-2.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[var(--text-secondary)] flex items-center gap-1"
                    >
                      <History className="h-3.5 w-3.5" /> History
                    </button>
                    <button
                      type="button"
                      onClick={() =>
                        reviewMutation.mutate({ id: d.id, decision: "approved" })
                      }
                      className="min-h-[34px] px-2.5 rounded-lg bg-teal-600 text-white font-semibold flex items-center gap-1"
                    >
                      <Check className="h-3.5 w-3.5" /> Approve
                    </button>
                    <button
                      type="button"
                      onClick={() =>
                        reviewMutation.mutate({ id: d.id, decision: "rejected" })
                      }
                      className="min-h-[34px] px-2.5 rounded-lg bg-rose-600 text-white font-semibold flex items-center gap-1"
                    >
                      <X className="h-3.5 w-3.5" /> Reject
                    </button>
                  </div>
                </div>

                {isEditing ? (
                  <div className="rounded-xl bg-[var(--bg-elevated)] p-3 space-y-2 text-xs">
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                      <label className="space-y-1">
                        <span className="font-bold text-teal-300">English</span>
                        <textarea
                          value={editEn}
                          onChange={(e) => setEditEn(e.target.value)}
                          rows={3}
                          className="w-full rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-2 text-xs"
                        />
                      </label>
                    </div>
                    <input
                      value={editNotes}
                      onChange={(e) => setEditNotes(e.target.value)}
                      placeholder="Reviewer note (why rewritten)..."
                      className="w-full rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-1.5"
                    />
                    <div className="flex justify-end gap-2">
                      <button
                        type="button"
                        onClick={() => setEditingId(null)}
                        className="min-h-[34px] px-3 rounded-lg border border-[var(--border-subtle)]"
                      >
                        Cancel
                      </button>
                      <button
                        type="button"
                        onClick={() =>
                          reviewMutation.mutate({
                            id: d.id,
                            decision: "rewrite",
                            en: editEn,
                            notes: editNotes,
                          })
                        }
                        className="min-h-[34px] px-3 rounded-lg bg-amber-600 text-white font-semibold"
                      >
                        Save Rewrite
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div className="rounded-xl bg-[var(--bg-elevated)] p-3">
                      <p className="text-[10px] uppercase font-bold text-teal-300 mb-1">English</p>
                      <p className="text-sm font-medium">{d.localizations.en}</p>
                    </div>
                  </div>
                )}

                {isHistoryOpen && historyData && historyData.id === d.id && (
                  <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 space-y-1.5 text-xs">
                    <p className="font-bold text-violet-200">
                      Approval History ({historyData.reviews.length})
                    </p>
                    {historyData.reviews.length === 0 ? (
                      <p className="text-[var(--text-secondary)]">No reviews recorded yet.</p>
                    ) : (
                      historyData.reviews.map((r) => (
                        <div key={r.id} className="flex flex-wrap justify-between gap-2">
                          <span>
                            <strong className="uppercase">{r.decision}</strong> by {r.reviewer}
                            {r.notes ? ` — ${r.notes}` : ""}
                          </span>
                          <span className="text-[var(--text-secondary)]">
                            {new Date(r.created_at).toLocaleString()}
                          </span>
                        </div>
                      ))
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
