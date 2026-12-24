"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { GameplayStage } from "@/components/games/GameplayStage";
import { Button, Notice, fieldClass } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { GameSessionSnapshot } from "@/lib/types";

export default function RoomPage() {
  const { code } = useParams<{ code: string }>();
  const [name, setName] = useState("");
  const [token, setToken] = useState<string | null>(null);
  const [selfId, setSelfId] = useState<string | null>(null);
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
        participant_id: string;
        session: GameSessionSnapshot;
      }>("/rooms/join/", {
        method: "POST",
        body: JSON.stringify({ code, display_name: name }),
      });
      setToken(res.participant_token);
      setSelfId(res.session_player_id ?? res.participant_id);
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
          actor_id: actorId ?? selfId,
          payload,
          expected_revision: session.state_revision,
          idempotency_key: crypto.randomUUID(),
        }),
      });
      setError("");
      setSession(updated);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  if (!token || !session) {
    return (
      <div className="flex min-h-dvh items-center justify-center p-5">
        <form onSubmit={joinRoom} className="w-full max-w-sm space-y-4 text-center">
          <h1 className="text-4xl font-extrabold">Join room</h1>
          <p className="text-5xl font-extrabold tracking-[0.25em] text-brand">{code}</p>
          <input required aria-label="Your name" value={name} onChange={(e) => setName(e.target.value)} placeholder="Your name, as in the game" className={fieldClass} />
          {error && <Notice>{error}</Notice>}
          <Button type="submit" size="lg" className="w-full">
            Join Party
          </Button>
        </form>
      </div>
    );
  }

  return (
    <GameplayStage
      session={session}
      selfPlayerId={selfId}
      errorMessage={error || null}
      onAction={sendRoomAction}
      onSkip={() => sendRoomAction("skip")}
    />
  );
}
