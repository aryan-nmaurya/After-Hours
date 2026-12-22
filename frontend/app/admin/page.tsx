"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Activity, ShieldCheck, Sparkles } from "lucide-react";
import { useState } from "react";
import { DraftReviewStudio } from "@/components/admin/DraftReviewStudio";
import { AppShell } from "@/components/layout/AppShell";
import { apiFetch } from "@/lib/api";

interface CoverageResponse {
  targets: {
    normal: number;
    teen: number;
    adult: number;
    total: number;
    localized_total: number;
    expansion_5k: {
      total: number;
      localized_total: number;
      categories: Record<string, number>;
    };
    combined: {
      total: number;
      localized_total: number;
    };
  };
  approved_totals: {
    normal: number;
    teen: number;
    adult: number;
    total: number;
    localized_total: number;
  };
  expansion_5k: {
    targets: Record<string, number>;
    approved: Record<string, number>;
    approved_total: number;
  };
  cells: {
    game_id: string;
    prompt_kind: string;
    targets: { normal: number; teen: number; adult: number };
    approved: { normal: number; teen: number; adult: number };
    draft: { normal: number; teen: number; adult: number };
  }[];
}

interface RetrievalIntelligenceResponse {
  retrieval_metrics: {
    total_calls: number;
    cache_hit_rate: number;
    exhaustions: number;
    p95_latency_ms: number;
  };
  underutilized_count: number;
  duplicate_clusters: { semantic_cluster_id: string; cluster_size: number }[];
}

interface QualityOverviewResponse {
  lifecycle_counts: Record<string, number>;
  evaluation_summary: {
    total_evaluated: number;
    passed_all_gates: number;
    rejected_or_failed: number;
    avg_overall_score: number;
    min_overall_score: number;
    min_dimension_score: number;
  };
  playtesting_summary: {
    total_feedback: number;
    entertainment_answers: Record<string, { yes: number; no: number }>;
  };
}

export default function AdminStudioPage() {
  const qc = useQueryClient();
  const [gameId, setGameId] = useState("truth_or_dare");
  const [kind, setKind] = useState("truth");
  const [bucket, setBucket] = useState("normal");
  const [contentPack, setContentPack] = useState("core_20k");

  const { data: coverage, error: authErr } = useQuery({
    queryKey: ["admin-coverage"],
    queryFn: () => apiFetch<CoverageResponse>("/admin/coverage-matrix/"),
    retry: false,
  });

  const { data: intel } = useQuery({
    queryKey: ["admin-retrieval-metrics"],
    queryFn: () => apiFetch<RetrievalIntelligenceResponse>("/admin/retrieval-metrics/"),
    enabled: !!coverage,
  });

  const { data: qualityOv } = useQuery({
    queryKey: ["admin-quality-overview"],
    queryFn: () => apiFetch<QualityOverviewResponse>("/admin/quality-overview/"),
    enabled: !!coverage,
  });

  const triggerJob = useMutation({
    mutationFn: () =>
      apiFetch("/admin/generation-jobs/", {
        method: "POST",
        body: JSON.stringify({
          game_id: gameId,
          prompt_kind: kind,
          maturity_bucket: bucket,
          content_pack: contentPack,
          target_count: 25,
        }),
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["admin-coverage"] });
      qc.invalidateQueries({ queryKey: ["admin-drafts"] });
    },
  });

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="font-[family-name:var(--font-display)] text-2xl sm:text-3xl font-bold flex items-center gap-2">
            <ShieldCheck className="h-6 w-6 text-violet-400" />
            Content Operations &amp; Question Intelligence
          </h1>
          <p className="text-sm text-[var(--text-secondary)] mt-1">
            15,000 English templates (12,000 core + 3,000 adult relationship), retrieval metrics,
            and review queue.
          </p>
        </div>

        {authErr ? (
          <div className="rounded-2xl border border-amber-500/40 bg-amber-500/10 p-6 text-sm text-amber-200">
            Reviewer or Staff permissions are required to access Content Operations. Sign in with a
            reviewer account or run the CLI management command `generate_content_batches`.
          </div>
        ) : coverage ? (
          <>
            {/* Summary Cards */}
            <div className="grid grid-cols-2 lg:grid-cols-5 gap-3">
              {(["normal", "teen", "adult"] as const).map((tier) => (
                <div
                  key={tier}
                  className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-4"
                >
                  <p className="text-xs uppercase text-[var(--text-secondary)]">
                    Core {tier}
                  </p>
                  <p className="font-[family-name:var(--font-display)] text-xl font-bold mt-1">
                    {coverage.approved_totals[tier]} / {coverage.targets[tier]}
                  </p>
                </div>
              ))}
              <div className="rounded-2xl border border-pink-500/40 bg-pink-500/10 p-4">
                <p className="text-xs uppercase text-pink-300">5K Adult Expansion</p>
                <p className="font-[family-name:var(--font-display)] text-xl font-bold mt-1">
                  {coverage.expansion_5k.approved_total} / {coverage.targets.expansion_5k.total}
                </p>
              </div>
              <div className="rounded-2xl border border-violet-500/40 bg-violet-500/10 p-4">
                <p className="text-xs uppercase text-violet-300">Combined Localized</p>
                <p className="font-[family-name:var(--font-display)] text-xl font-bold mt-1">
                  {coverage.approved_totals.localized_total} /{" "}
                  {coverage.targets.combined.localized_total}
                </p>
              </div>
            </div>

            {/* Question Retrieval & Caching Intelligence */}
            {intel && (
              <div className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 space-y-3">
                <h2 className="font-bold text-base flex items-center gap-2">
                  <Activity className="h-4 w-4 text-teal-400" />
                  Retrieval &amp; Anti-Repetition Telemetry
                </h2>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                  <div className="rounded-xl bg-[var(--bg-elevated)] p-3">
                    <p className="text-[var(--text-secondary)]">Retrieval p95</p>
                    <p className="text-lg font-bold text-teal-300">
                      {intel.retrieval_metrics.p95_latency_ms} ms
                    </p>
                  </div>
                  <div className="rounded-xl bg-[var(--bg-elevated)] p-3">
                    <p className="text-[var(--text-secondary)]">Cache Hit Rate</p>
                    <p className="text-lg font-bold">
                      {Math.round(intel.retrieval_metrics.cache_hit_rate * 100)}%
                    </p>
                  </div>
                  <div className="rounded-xl bg-[var(--bg-elevated)] p-3">
                    <p className="text-[var(--text-secondary)]">Pool Exhaustions</p>
                    <p className="text-lg font-bold">{intel.retrieval_metrics.exhaustions}</p>
                  </div>
                  <div className="rounded-xl bg-[var(--bg-elevated)] p-3">
                    <p className="text-[var(--text-secondary)]">Underutilized Prompts</p>
                    <p className="text-lg font-bold">{intel.underutilized_count}</p>
                  </div>
                </div>
              </div>
            )}

            {/* Batch Generator Trigger */}
            <div className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 space-y-3">
              <h2 className="font-bold text-base flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-pink-400" />
                Run Gemini Batch Job (25 Drafts)
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-5 gap-2">
                <select
                  value={contentPack}
                  onChange={(e) => setContentPack(e.target.value)}
                  className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm min-h-[44px]"
                >
                  <option value="core_20k">Core 20K</option>
                  <option value="adult_relationship_5k">5K Adult Expansion</option>
                </select>
                <input
                  value={gameId}
                  onChange={(e) => setGameId(e.target.value)}
                  className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm min-h-[44px]"
                  placeholder="game_id"
                />
                <input
                  value={kind}
                  onChange={(e) => setKind(e.target.value)}
                  className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm min-h-[44px]"
                  placeholder="prompt_kind"
                />
                <select
                  value={bucket}
                  onChange={(e) => setBucket(e.target.value)}
                  className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-sm min-h-[44px]"
                >
                  <option value="normal">Normal</option>
                  <option value="teen">Teen</option>
                  <option value="adult">Adult</option>
                </select>
                <button
                  type="button"
                  onClick={() => triggerJob.mutate()}
                  className="min-h-[44px] rounded-xl bg-violet-600 hover:bg-violet-500 text-white text-sm font-semibold"
                >
                  Generate Batch
                </button>
              </div>
            </div>

            {/* Quality QA & Playtesting Calibration Panel */}
            {qualityOv && (
              <div className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 space-y-3">
                <h2 className="font-bold text-base flex items-center gap-2">
                  <Sparkles className="h-4 w-4 text-pink-400" />
                  Content Intelligence &amp; Playtest Calibration
                </h2>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                  <div className="rounded-xl bg-[var(--bg-elevated)] p-3">
                    <p className="text-[var(--text-secondary)]">AI Critic Passed (9+/10)</p>
                    <p className="font-bold text-base mt-0.5 text-teal-300">
                      {qualityOv.evaluation_summary.passed_all_gates} /{" "}
                      {qualityOv.evaluation_summary.total_evaluated}
                    </p>
                  </div>
                  <div className="rounded-xl bg-[var(--bg-elevated)] p-3">
                    <p className="text-[var(--text-secondary)]">Critic Avg / Min</p>
                    <p className="font-bold text-base mt-0.5">
                      {qualityOv.evaluation_summary.avg_overall_score} /{" "}
                      {qualityOv.evaluation_summary.min_dimension_score}
                    </p>
                  </div>
                  <div className="rounded-xl bg-[var(--bg-elevated)] p-3">
                    <p className="text-[var(--text-secondary)]">Feedback submissions</p>
                    <p className="font-bold text-base mt-0.5">{qualityOv.playtesting_summary.total_feedback}</p>
                  </div>

                </div>
                <dl className="mt-3 grid gap-2 sm:grid-cols-2">
                  {Object.entries({
                    entertaining: "Entertaining",
                    memorable_reaction: "Memorable reaction",
                    interaction: "Got players interacting",
                    predictable: "Predictable",
                    confusing: "Confusing",
                    similar_again: "Would play a similar card",
                  }).map(([key, label]) => {
                    const count = qualityOv.playtesting_summary.entertainment_answers[key];
                    return (
                      <div key={key} className="flex justify-between gap-3 text-sm">
                        <dt>{label}</dt>
                        <dd>{count ? `${count.yes} yes / ${count.no} no` : "No responses"}</dd>
                      </div>
                    );
                  })}
                </dl>

              </div>
            )}

            {/* 5K Adult Expansion Breakdown */}
            <div className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 space-y-3">
              <h2 className="font-bold text-base">
                5,000 Adult Relationship Expansion Breakdown
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs">
                {Object.entries(coverage.expansion_5k.targets).map(([cat, target]) => (
                  <div
                    key={cat}
                    className="flex justify-between rounded-xl bg-[var(--bg-elevated)] px-3 py-2"
                  >
                    <span className="capitalize">{cat.replaceAll("_", " ")}</span>
                    <span className="font-semibold">
                      {coverage.expansion_5k.approved[cat] || 0} / {target}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Core 20K Coverage Matrix Table */}
            <div className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] overflow-x-auto">
              <table className="w-full text-left text-xs sm:text-sm">
                <thead className="border-b border-[var(--border-subtle)] text-[var(--text-secondary)]">
                  <tr>
                    <th className="p-3">Core 20K Game / Kind</th>
                    <th className="p-3">Normal</th>
                    <th className="p-3">Teen</th>
                    <th className="p-3">Adult</th>
                  </tr>
                </thead>
                <tbody>
                  {coverage.cells.map((c) => (
                    <tr
                      key={`${c.game_id}-${c.prompt_kind}`}
                      className="border-b border-[var(--border-subtle)] last:border-0"
                    >
                      <td className="p-3 font-medium">
                        {c.game_id} ({c.prompt_kind})
                      </td>
                      <td className="p-3">
                        {c.approved.normal} / {c.targets.normal}
                      </td>
                      <td className="p-3">
                        {c.approved.teen} / {c.targets.teen}
                      </td>
                      <td className="p-3">
                        {c.approved.adult} / {c.targets.adult}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Restricted Content-Review & Draft Playtest Studio */}
            <DraftReviewStudio />
          </>
        ) : null}
      </div>
    </AppShell>
  );
}
