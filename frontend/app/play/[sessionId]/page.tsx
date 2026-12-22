"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { QRCodeSVG } from "qrcode.react";
import { useParams, useRouter } from "next/navigation";
import { useState } from "react";
import { GameplayStage } from "@/components/games/GameplayStage";
import { apiFetch } from "@/lib/api";
import { GameSessionSnapshot, MoodMode } from "@/lib/types";

export default function PlaySessionPage() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const router = useRouter();
  const qc = useQueryClient();
  const [roomInfo, setRoomInfo] = useState<{ code: string } | null>(null);

  const { data: session, isLoading, error } = useQuery({
    queryKey: ["session", sessionId],
    queryFn: () => apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/`),
  });

  const actionMutation = useMutation({
    mutationFn: ({
      actionType,
      payload,
      actorId,
    }: {
      actionType: string;
      payload?: Record<string, unknown>;
      actorId?: string | null;
    }) =>
      apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/actions/`, {
        method: "POST",
        body: JSON.stringify({
          action_type: actionType,
          actor_id: actorId ?? null,
          payload: payload || {},
          expected_revision: session?.state_revision,
          idempotency_key: crypto.randomUUID(),
        }),
      }),
    onSuccess: (updated) => qc.setQueryData(["session", sessionId], updated),
  });

  const skipMutation = useMutation({
    mutationFn: () =>
      apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/skip/`, {
        method: "POST",
        body: JSON.stringify({
          expected_revision: session?.state_revision,
          idempotency_key: crypto.randomUUID(),
        }),
      }),
    onSuccess: (updated) => qc.setQueryData(["session", sessionId], updated),
  });

  const declineMutation = useMutation({
    mutationFn: () =>
      apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/decline/`, {
        method: "POST",
        body: JSON.stringify({
          expected_revision: session?.state_revision,
          idempotency_key: crypto.randomUUID(),
        }),
      }),
    onSuccess: (updated) => qc.setQueryData(["session", sessionId], updated),
  });

  const pauseMutation = useMutation({
    mutationFn: () => apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/pause/`, { method: "POST" }),
    onSuccess: (updated) => qc.setQueryData(["session", sessionId], updated),
  });

  const resumeMutation = useMutation({
    mutationFn: () => apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/resume/`, { method: "POST" }),
    onSuccess: (updated) => qc.setQueryData(["session", sessionId], updated),
  });

  const finishMutation = useMutation({
    mutationFn: () => apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/finish/`, { method: "POST" }),
    onSuccess: (updated) => qc.setQueryData(["session", sessionId], updated),
  });

  const replayMutation = useMutation({
    mutationFn: async () => {
      const cloned = await apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/replay/`, {
        method: "POST",
      });
      return apiFetch<GameSessionSnapshot>(`/sessions/${cloned.id}/start/`, {
        method: "POST",
      });
    },
    onSuccess: (started) => router.push(`/play/${started.id}`),
  });

  const openRoomMutation = useMutation({
    mutationFn: () =>
      apiFetch<{ code: string }>("/rooms/", {
        method: "POST",
        body: JSON.stringify({ session_id: sessionId }),
      }),
    onSuccess: (data) => setRoomInfo(data),
  });

  const reportMutation = useMutation({
    mutationFn: (reason: string) =>
      apiFetch("/reports/", {
        method: "POST",
        body: JSON.stringify({
          session: sessionId,
          template: session?.current_round?.rendered_payload?.template_id || null,
          reason,
        }),
      }),
  });

  const moodMutation = useMutation({
    mutationFn: ({ moodMode, selectedMoods }: { moodMode: MoodMode; selectedMoods: string[] }) =>
      apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/moods/`, {
        method: "POST",
        body: JSON.stringify({ mood_mode: moodMode, selected_moods: selectedMoods }),
      }),
    onSuccess: (updated) => qc.setQueryData(["session", sessionId], updated),
  });

  const playtestMutation = useMutation({
    mutationFn: (liked: boolean) =>
      apiFetch("/playtesting/feedback/", {
        method: "POST",
        body: JSON.stringify({
          template_id: session?.current_round?.rendered_payload?.template_id,
          entertainment_answers: { entertaining: liked },
        }),
      }),
  });

  if (isLoading) {
    return (
      <div className="min-h-dvh flex items-center justify-center text-sm text-[var(--text-secondary)]">
        Loading session stage...
      </div>
    );
  }

  if (error || !session) {
    return (
      <div className="min-h-dvh flex flex-col items-center justify-center gap-4 p-6 text-center">
        <p className="text-sm text-rose-400">Could not load session.</p>
        <a href="/home" className="min-h-[44px] px-5 rounded-xl bg-violet-600 text-white flex items-center">
          Return Home
        </a>
      </div>
    );
  }

  const origin = typeof window !== "undefined" ? window.location.origin : "http://localhost:3000";

  return (
    <div className="min-h-dvh bg-[var(--bg-canvas)]">
      {roomInfo && (
        <div className="fixed inset-0 z-50 bg-black/70 flex items-center justify-center p-4">
          <div className="rounded-3xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-6 max-w-sm w-full text-center space-y-4">
            <h2 className="font-[family-name:var(--font-display)] text-xl font-bold">
              Room Code: {roomInfo.code}
            </h2>
            <div className="bg-white p-4 rounded-2xl inline-block">
              <QRCodeSVG value={`${origin}/room/${roomInfo.code}`} size={168} />
            </div>
            <p className="text-xs text-[var(--text-secondary)]">
              TV Display: <span className="text-violet-300">/display/{roomInfo.code}</span>
            </p>
            <button
              type="button"
              onClick={() => setRoomInfo(null)}
              className="w-full min-h-[44px] rounded-xl bg-violet-600 text-white font-semibold text-sm"
            >
              Close
            </button>
          </div>
        </div>
      )}

      <GameplayStage
        session={session}
        onAction={(actionType, payload, actorId) =>
          actionMutation.mutate({ actionType, payload, actorId })
        }
        onSkip={() => skipMutation.mutate()}
        onDecline={() => declineMutation.mutate()}
        onPause={() => pauseMutation.mutate()}
        onResume={() => resumeMutation.mutate()}
        onFinish={() => finishMutation.mutate()}
        onReplay={() => replayMutation.mutate()}
        onReport={(reason) => reportMutation.mutate(reason)}
        onOpenRoom={() => openRoomMutation.mutate()}
        onUpdateMoods={(moodMode, selectedMoods) =>
          moodMutation.mutate({ moodMode, selectedMoods })
        }
        onPlaytestRate={(liked) => playtestMutation.mutate(liked)}
        isBusy={
          actionMutation.isPending ||
          skipMutation.isPending ||
          declineMutation.isPending ||
          moodMutation.isPending
        }
      />
    </div>
  );
}
