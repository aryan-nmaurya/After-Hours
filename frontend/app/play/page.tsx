"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { QRCodeSVG } from "qrcode.react";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";
import { GameplayStage } from "@/components/games/GameplayStage";
import { Button, ButtonLink, Sheet, Skeleton } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { NATIVE } from "@/lib/platform";
import { GameSessionSnapshot, MoodMode } from "@/lib/types";

function PlaySession() {
  // A query parameter, not a path segment: the Android build can only serve pages known at build time.
  const sessionId = useSearchParams().get("id") ?? "";
  const router = useRouter();
  const qc = useQueryClient();
  const [room, setRoom] = useState<{ code: string; display_token: string } | null>(null);
  const [roomShown, setRoomShown] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);

  const { data: session, isLoading, error } = useQuery({
    queryKey: ["session", sessionId],
    queryFn: () => apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/`),
    // Once others can act from their own phones, keep the host's screen current.
    refetchInterval: room ? 3000 : false,
  });

  const applied = (updated: GameSessionSnapshot) => {
    setProblem(null);
    qc.setQueryData(["session", sessionId], updated);
  };
  // Show what went wrong and reload, in case the screen was simply out of date.
  const failed = (err: Error) => {
    setProblem(err.message);
    qc.invalidateQueries({ queryKey: ["session", sessionId] });
  };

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
    onSuccess: applied,
    onError: failed,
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
    onSuccess: applied,
    onError: failed,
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
    onSuccess: applied,
    onError: failed,
  });

  const pauseMutation = useMutation({
    mutationFn: () => apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/pause/`, { method: "POST" }),
    onSuccess: applied,
    onError: failed,
  });

  const resumeMutation = useMutation({
    mutationFn: () => apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/resume/`, { method: "POST" }),
    onSuccess: applied,
    onError: failed,
  });

  const finishMutation = useMutation({
    mutationFn: () => apiFetch<GameSessionSnapshot>(`/sessions/${sessionId}/finish/`, { method: "POST" }),
    onSuccess: (updated) => {
      applied(updated);
      qc.invalidateQueries({ queryKey: ["history"] });
    },
    onError: failed,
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
    onSuccess: (started) => router.push(`/play?id=${started.id}`),
  });

  const openRoomMutation = useMutation({
    mutationFn: () =>
      apiFetch<{ code: string; display_token: string }>("/rooms/", {
        method: "POST",
        body: JSON.stringify({ session_id: sessionId }),
      }),
    onSuccess: (data) => {
      setRoom(data);
      setRoomShown(true);
    },
    onError: failed,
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
    onSuccess: applied,
    onError: failed,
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
      <div className="mx-auto max-w-2xl space-y-4 p-4" aria-label="Loading game">
        <Skeleton className="h-12" />
        <Skeleton className="h-96" />
      </div>
    );
  }

  if (error || !session) {
    return (
      <div className="flex min-h-dvh flex-col items-center justify-center gap-4 p-6 text-center">
        <p className="text-xl font-bold">We couldn&apos;t open that game.</p>
        <ButtonLink href="/home">Back Home</ButtonLink>
      </div>
    );
  }

  const origin = typeof window !== "undefined" ? window.location.origin : "";

  return (
    <>
      <Sheet open={roomShown && room !== null} onClose={() => setRoomShown(false)} title={`Room ${room?.code ?? ""}`}>
        {room && (
          <div className="space-y-4 text-center">
            <div className="inline-block rounded-3xl bg-white p-4">
              <QRCodeSVG value={`${origin}/room/${room.code}`} size={176} />
            </div>
            <p className="text-soft">Friends scan this to play from their own phones.</p>
            <Button
              variant="secondary"
              className="w-full"
              onClick={() => navigator.clipboard?.writeText(`${origin}/display/${room.code}#${room.display_token}`)}
            >
              Copy the TV screen link
            </Button>
          </div>
        )}
      </Sheet>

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
        onReport={NATIVE ? undefined : (reason) => reportMutation.mutate(reason)}
        onOpenRoom={NATIVE ? undefined : () => (room ? setRoomShown(true) : openRoomMutation.mutate())}
        errorMessage={problem}
        onUpdateMoods={(moodMode, selectedMoods) =>
          moodMutation.mutate({ moodMode, selectedMoods })
        }
        onPlaytestRate={NATIVE ? undefined : (liked) => playtestMutation.mutate(liked)}
        isBusy={
          actionMutation.isPending ||
          skipMutation.isPending ||
          declineMutation.isPending ||
          moodMutation.isPending
        }
      />
    </>
  );
}

export default function PlayPage() {
  return (
    <Suspense fallback={<Skeleton className="m-4 h-96" />}>
      <PlaySession />
    </Suspense>
  );
}
