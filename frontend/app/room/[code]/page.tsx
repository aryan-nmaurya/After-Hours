"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { GameplayStage } from "@/components/games/GameplayStage";
import { apiFetch } from "@/lib/api";
import { GameSessionSnapshot } from "@/lib/types";

export default function RoomPage() {
  const { code } = useParams<{ code: string }>();
  const [name, setName] = useState("");
  const [token, setToken] = useState<string | null>(null);
  const [sessionPlayerId, setSessionPlayerId] = useState<string | null>(null);
  const [session, setSession] = useState<GameSessionSnapshot | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!token) return;
    const wsBase =
      process.env.NEXT_PUBLIC_WS_URL ||
      `${window.location.protocol === "https:" ? "wss:" : "ws:"}//${window.location.hostname}:8000/ws`;
    let ws: WebSocket | null = null;
    try {
      ws = new WebSocket(`${wsBase}/rooms/${code}/`);
      ws.onopen = () => {
        ws?.send(JSON.stringify({ type: "authenticate", token }));
      };
      ws.onmessage = (ev) => {
        try {
          const msg = JSON.parse(ev.data);
          if (msg.payload?.session) {
            setSession(msg.payload.session);
          }
        } catch {
          // Ignore malformed frame
        }
      };
    } catch {
      // Fallback polling below
    }
    const poll = setInterval(() => {
      apiFetch<{ session: GameSessionSnapshot }>(`/rooms/${code}/`, { roomToken: token })
        .then((d) => setSession(d.session))
        .catch(() => undefined);
    }, 5000);
    return () => {
      clearInterval(poll);
      ws?.close();
    };
  }, [code, token]);

  const joinRoom = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      const res = await apiFetch<{
        participant_token: string;
        session_player_id: string | null;
        session: GameSessionSnapshot;
      }>("/rooms/join/", {
        method: "POST",
        body: JSON.stringify({ code, display_name: name }),
      });
      setToken(res.participant_token);
      setSessionPlayerId(res.session_player_id);
      setSession(res.session);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const sendRoomAction = async (
    actionType: string,
    payload: Record<string, unknown> = {},
    actorId?: string | null
  ) => {
    if (!token || !session) return;
    try {
      const updated = await apiFetch<GameSessionSnapshot>(`/rooms/${code}/actions/`, {
        method: "POST",
        roomToken: token,
        body: JSON.stringify({
          action_type: actionType,
          actor_id: actorId ?? sessionPlayerId,
          payload,
          expected_revision: session.state_revision,
          idempotency_key: crypto.randomUUID(),
        }),
      });
      setSession(updated);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  if (!token || !session) {
    return (
      <div className="min-h-dvh flex items-center justify-center p-4">
        <form
          onSubmit={joinRoom}
          className="w-full max-w-md rounded-3xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-6 space-y-4"
        >
          <h1 className="font-[family-name:var(--font-display)] text-2xl font-bold">
            Join Room {code}
          </h1>
          <input
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Your display name"
            className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-sm min-h-[44px]"
          />
          {error && <p className="text-xs text-rose-400">{error}</p>}
          <button
            type="submit"
            className="w-full min-h-[48px] rounded-xl bg-violet-600 text-white font-semibold text-sm"
          >
            Join Party
          </button>
        </form>
      </div>
    );
  }

  return (
    <GameplayStage
      session={session}
      onAction={sendRoomAction}
      onSkip={() => sendRoomAction("skip")}
      onFinish={() => undefined}
    />
  );
}
