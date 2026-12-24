"use client";

import { useQuery } from "@tanstack/react-query";
import { Activity, Sparkles } from "lucide-react";
import { DraftReviewStudio } from "@/components/admin/DraftReviewStudio";
import { AppShell } from "@/components/layout/AppShell";
import { PageTitle } from "@/components/ui";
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
  playtesting_summary: {
    total_feedback: number;
    entertainment_answers: Record<string, { yes: number; no: number }>;
  };
}

export default function AdminStudioPage() {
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

  return (
    <AppShell>
      <div className="space-y-6">
        <PageTitle title="Content Studio" sub="15,000 cards: 12,000 core and 3,000 for adult couples. Coverage, delivery and review." />

        {authErr ? (
          <div className="rounded-2xl border border-line bg-raised p-6 text-sm text-sun">
            Reviewer or Staff permissions are required to access Content Operations. Sign in with a
            reviewer account.
          </div>
        ) : coverage ? (
          <>
            {/* Summary Cards */}
            <div className="grid grid-cols-2 lg:grid-cols-5 gap-3">
              {(["normal", "teen", "adult"] as const).map((tier) => (
                <div
                  key={tier}
                  className="rounded-3xl bg-surface p-4"
                >
                  <p className="text-xs uppercase text-soft">
                    Core {tier}
                  </p>
                  <p className="[font-family:var(--font-display)] text-xl font-bold mt-1">
                    {coverage.approved_totals[tier]} / {coverage.targets[tier]}
                  </p>
                </div>
              ))}
              <div className="rounded-2xl border border-line bg-raised p-4">
                <p className="text-xs uppercase text-brand">Adult couples</p>
                <p className="[font-family:var(--font-display)] text-xl font-bold mt-1">
                  {coverage.expansion_5k.approved_total} / {coverage.targets.expansion_5k.total}
                </p>
              </div>
              <div className="rounded-2xl border border-line bg-raised p-4">
                <p className="text-xs uppercase text-brand">All approved</p>
                <p className="[font-family:var(--font-display)] text-xl font-bold mt-1">
                  {coverage.approved_totals.localized_total} /{" "}
                  {coverage.targets.combined.localized_total}
                </p>
              </div>
            </div>

            {/* Question Retrieval & Caching Intelligence */}
            {intel && (
              <div className="rounded-3xl bg-surface p-5 space-y-3">
                <h2 className="font-bold text-base flex items-center gap-2">
                  <Activity className="h-4 w-4 text-ok" />
                  Card delivery
                </h2>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                  <div className="rounded-2xl bg-raised p-3">
                    <p className="text-soft">Slowest 1 in 20</p>
                    <p className="text-lg font-bold text-ok">
                      {intel.retrieval_metrics.p95_latency_ms} ms
                    </p>
                  </div>
                  <div className="rounded-2xl bg-raised p-3">
                    <p className="text-soft">Served from memory</p>
                    <p className="text-lg font-bold">
                      {Math.round(intel.retrieval_metrics.cache_hit_rate * 100)}%
                    </p>
                  </div>
                  <div className="rounded-2xl bg-raised p-3">
                    <p className="text-soft">Times a deck ran out</p>
                    <p className="text-lg font-bold">{intel.retrieval_metrics.exhaustions}</p>
                  </div>
                  <div className="rounded-2xl bg-raised p-3">
                    <p className="text-soft">Rarely shown cards</p>
                    <p className="text-lg font-bold">{intel.underutilized_count}</p>
                  </div>
                </div>
              </div>
            )}

            {/* Quality QA & Playtesting Calibration Panel */}
            {qualityOv && (
              <div className="rounded-3xl bg-surface p-5 space-y-3">
                <h2 className="font-bold text-base flex items-center gap-2">
                  <Sparkles className="h-4 w-4 text-brand" />
                  Playtest Calibration
                </h2>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                  <div className="rounded-2xl bg-raised p-3">
                    <p className="text-soft">Feedback submissions</p>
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

            {/* Adult couples Breakdown */}
            <div className="rounded-3xl bg-surface p-5 space-y-3">
              <h2 className="font-bold text-base">
                5,000 Adult Relationship Expansion Breakdown
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs">
                {Object.entries(coverage.expansion_5k.targets).map(([cat, target]) => (
                  <div
                    key={cat}
                    className="flex justify-between rounded-2xl bg-raised px-3 py-2"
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
            <div className="rounded-3xl bg-surface overflow-x-auto">
              <table className="w-full text-left text-xs sm:text-sm">
                <thead className="border-b border-line text-soft">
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
                      className="border-b border-line last:border-0"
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
