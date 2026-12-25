"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import {
  Check,
  Copy,
  Crown,
  Lock,
  Play,
  QrCode,
  RefreshCw,
  ShieldAlert,
  Unlock,
  UserPlus,
  UserX,
  Wifi,
  WifiOff,
  ArrowLeft,
} from "lucide-react";
import Link from "next/link";
import { QRCodeSVG } from "qrcode.react";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { GameplayStage } from "@/components/games/GameplayStage";
import { GameEmblem } from "@/components/games/GameArtwork";
import { MoodGrid } from "@/components/MoodArt";
import { QrScanner } from "@/components/multiplayer/QrScanner";
import { AppShell } from "@/components/layout/AppShell";
import { Avatar, Button, Chip, IconButton, Notice, cx, fieldClass, playerColor } from "@/components/ui";
import { MOOD_CATALOGUE } from "@/features/games/pilotPack";
import { listOfflineGameDefinitions } from "@/features/games/registry";
import { gameTheme } from "@/features/games/theme";
import { apiFetch } from "@/lib/api";
import {
  LanMultiplayer,
  ageBandFromAge,
  buildInviteUrl,
  clearLanReconnect,
  computeLobbyMaxMaturity,
  generateRoomCode,
  generateSecretKey,
  loadLanReconnect,
  parseInviteUrl,
  sanitizeForViewer,
  saveLanReconnect,
  type DiscoveredRoom,
  type LobbyPlayer,
} from "@/lib/lan";
import { NATIVE } from "@/lib/platform";
import type { GameDefinition, GameSessionSnapshot, MaturityMode, MoodMode } from "@/lib/types";

type ScreenMode = "choose" | "host_lobby" | "join_browse" | "join_lobby" | "playing";

const HOST_ONLY_ACTIONS = new Set([
  "skip",
  "decline",
  "pause",
  "resume",
  "finish",
  "complete",
  "reveal",
  "pick_winner",
  "judge",
  "finish_burst",
]);

export default function MultiplayerPage() {
  const [screen, setScreen] = useState<ScreenMode>("choose");
  const [error, setError] = useState<string | null>(null);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  // Local player identity
  const [myName, setMyName] = useState("");
  const [myAge, setMyAge] = useState("22");
  const [myAdultVerified, setMyAdultVerified] = useState(false);

  // Host state
  const [roomCode, setRoomCode] = useState("");
  const [roomKey, setRoomKey] = useState("");
  const [roomName, setRoomName] = useState("After Hours Party");
  const [hostIp, setHostIp] = useState("");
  const [hostPort, setHostPort] = useState(45877);
  const [roomLocked, setRoomLocked] = useState(false);
  const [lobbyPlayers, setLobbyPlayers] = useState<LobbyPlayer[]>([]);

  // Host game settings
  const [selectedGames, setSelectedGames] = useState<string[]>(["truth_or_dare", "never_have_i_ever", "most_likely_to"]);
  const [moodMode, setMoodMode] = useState<MoodMode>("mix");
  const [moods, setMoods] = useState<string[]>(["funny", "icebreaker"]);
  const [maturityMode, setMaturityMode] = useState<MaturityMode>("normal");
  const [roundLimit, setRoundLimit] = useState<number | null>(10);

  // Joiner discovery & manual connect
  const [discovered, setDiscovered] = useState<DiscoveredRoom[]>([]);
  const [manualInput, setManualInput] = useState("");
  const [manualKey, setManualKey] = useState("");
  const [scannerOpen, setScannerOpen] = useState(false);
  const [connState, setConnState] = useState<"connected" | "reconnecting" | "host_paused">("connected");
  const [myReady, setMyReady] = useState(true);
  const [selfPlayerId, setSelfPlayerId] = useState<string | null>(null);
  const [isHost, setIsHost] = useState(false);

  // Active synchronized game session
  const [session, setSession] = useState<GameSessionSnapshot | null>(null);

  const sessionRef = useRef<GameSessionSnapshot | null>(null);
  const lobbyRef = useRef<LobbyPlayer[]>([]);
  const roomKeyRef = useRef("");
  const roomLockedRef = useRef(false);
  const roomCodeRef = useRef("");
  const roomNameRef = useRef("");
  const maturityRef = useRef<MaturityMode>("normal");
  const processedKeysRef = useRef<Set<string>>(new Set());
  const joinTargetRef = useRef<{ host: string; port: number; code: string; key: string } | null>(null);
  const reconnectTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const webWsRef = useRef<WebSocket | null>(null);

  sessionRef.current = session;
  lobbyRef.current = lobbyPlayers;
  roomKeyRef.current = roomKey;
  roomLockedRef.current = roomLocked;
  roomCodeRef.current = roomCode;
  roomNameRef.current = roomName;
  maturityRef.current = maturityMode;

  const { data: games = [] } = useQuery({
    queryKey: ["games"],
    queryFn: () => apiFetch<GameDefinition[]>("/games/"),
    placeholderData: listOfflineGameDefinitions(),
  });

  const maxAllowedMaturity = useMemo(() => computeLobbyMaxMaturity(lobbyPlayers), [lobbyPlayers]);

  useEffect(() => {
    const order: MaturityMode[] = ["normal", "teen", "adult"];
    if (order.indexOf(maturityMode) > order.indexOf(maxAllowedMaturity)) {
      setMaturityMode(maxAllowedMaturity);
    }
    if (maxAllowedMaturity !== "adult") {
      setMoods((prev) => {
        const cleaned = prev.filter((m) => m !== "spicy");
        return cleaned.length ? cleaned : ["funny"];
      });
    }
  }, [maxAllowedMaturity, maturityMode]);

  const parsedAge = myAge.trim() ? Number(myAge) : null;
  const hostAgeBand = ageBandFromAge(parsedAge);

  const inviteUrl = useMemo(
    () =>
      hostIp && roomCode && roomKey
        ? buildInviteUrl({ ip: hostIp, port: hostPort, code: roomCode, key: roomKey })
        : "",
    [hostIp, hostPort, roomCode, roomKey]
  );

  // Push sanitized session snapshot to every connected phone + update host screen.
  const broadcastSession = useCallback(async (updated: GameSessionSnapshot) => {
    setSession(updated);
    const players = lobbyRef.current;
    const hostEntry = players.find((p) => p.is_host);
    // Keep host private answers hidden before reveal too!
    const hostSafe = await sanitizeForViewer(updated, hostEntry?.session_player_id ?? null, true);
    setSession(hostSafe);

    for (const p of players) {
      if (p.is_host || !p.clientId || !p.connected) continue;
      const safe = await sanitizeForViewer(updated, p.session_player_id ?? null, false);
      const msg = JSON.stringify({
        type: "session_snapshot",
        session: safe,
        selfPlayerId: p.session_player_id ?? null,
      });
      if (NATIVE) {
        void LanMultiplayer.hostSendTo({ clientId: p.clientId, message: msg });
      }
    }
  }, []);

  const broadcastLobby = useCallback((players: LobbyPlayer[], locked = roomLockedRef.current, maturity = maturityRef.current) => {
    const publicPlayers = players.map((p) => ({
      id: p.id,
      display_name: p.display_name,
      age: p.age,
      age_band: p.age_band,
      adult_verified: p.adult_verified,
      is_host: p.is_host,
      is_ready: p.is_ready,
      connected: p.connected,
      session_player_id: p.session_player_id,
    }));
    const msg = JSON.stringify({
      type: "lobby_state",
      code: roomCodeRef.current,
      roomName: roomNameRef.current,
      locked,
      maturity,
      players: publicPlayers,
    });
    if (NATIVE) {
      void LanMultiplayer.hostBroadcast({ message: msg });
      void LanMultiplayer.hostUpdateInfo({
        code: roomCodeRef.current,
        roomName: roomNameRef.current,
        playerCount: players.length,
        maturity,
        locked,
      });
    }
  }, []);

  // Execute a validated game action on the host's authoritative engine.
  const executeHostAction = useCallback(
    async (
      actionType: string,
      payload: Record<string, unknown>,
      actorId: string | null,
      idempotencyKey: string,
      isSenderHost: boolean
    ): Promise<string | null> => {
      const current = sessionRef.current;
      if (!current) return "No active game.";
      if (processedKeysRef.current.has(idempotencyKey)) return null;
      if (HOST_ONLY_ACTIONS.has(actionType) && !isSenderHost) {
        return "Only the host can do that.";
      }
      const rnd = current.current_round;
      const secretActions = new Set(["submit_statements", "submit_secret_answer", "choose_kind", "pick_option"]);
      if (secretActions.has(actionType) && rnd?.active_player_id && actorId !== rnd.active_player_id && !isSenderHost) {
        return "Wait for your turn to do that.";
      }

      processedKeysRef.current.add(idempotencyKey);
      try {
        let updated: GameSessionSnapshot;
        if (actionType === "skip") {
          updated = await apiFetch<GameSessionSnapshot>(`/sessions/${current.id}/skip/`, {
            method: "POST",
            body: JSON.stringify({ expected_revision: current.state_revision, idempotency_key: idempotencyKey }),
          });
        } else if (actionType === "decline") {
          updated = await apiFetch<GameSessionSnapshot>(`/sessions/${current.id}/decline/`, {
            method: "POST",
            body: JSON.stringify({ expected_revision: current.state_revision, idempotency_key: idempotencyKey }),
          });
        } else if (actionType === "pause") {
          updated = await apiFetch<GameSessionSnapshot>(`/sessions/${current.id}/pause/`, { method: "POST" });
        } else if (actionType === "resume") {
          updated = await apiFetch<GameSessionSnapshot>(`/sessions/${current.id}/resume/`, { method: "POST" });
        } else if (actionType === "finish") {
          updated = await apiFetch<GameSessionSnapshot>(`/sessions/${current.id}/finish/`, { method: "POST" });
        } else {
          updated = await apiFetch<GameSessionSnapshot>(`/sessions/${current.id}/actions/`, {
            method: "POST",
            body: JSON.stringify({
              action_type: actionType,
              actor_id: actorId,
              payload,
              expected_revision: current.state_revision,
              idempotency_key: idempotencyKey,
            }),
          });
        }
        await broadcastSession(updated);
        setError(null);
        return null;
      } catch (err) {
        processedKeysRef.current.delete(idempotencyKey);
        return (err as Error).message || "Action failed.";
      }
    },
    [broadcastSession]
  );

  // Handle incoming message on HOST from a joining phone.
  const handleHostClientMessage = useCallback(
    async (clientId: string, raw: string) => {
      let msg: Record<string, unknown>;
      try {
        msg = JSON.parse(raw);
      } catch {
        return;
      }
      const type = String(msg.type || "");

      if (type === "join") {
        const suppliedKey = String(msg.key || "");
        const reconnectToken = String(msg.reconnectToken || "");
        const name = String(msg.name || "").trim().slice(0, 40) || "Player";
        const ageVal = typeof msg.age === "number" && !Number.isNaN(msg.age) ? msg.age : null;
        const adultVerified = Boolean(msg.adultVerified);

        // Allow seamless reconnection using a valid token (never creates duplicate player!).
        const existing = reconnectToken
          ? lobbyRef.current.find((p) => p.reconnect_token === reconnectToken)
          : undefined;
        if (existing) {
          const next = lobbyRef.current.map((p) =>
            p.id === existing.id ? { ...p, clientId, connected: true } : p
          );
          setLobbyPlayers(next);
          broadcastLobby(next);
          const welcome = JSON.stringify({
            type: "joined",
            playerId: existing.id,
            sessionPlayerId: existing.session_player_id ?? null,
            reconnectToken: existing.reconnect_token,
            roomName: roomNameRef.current,
            code: roomCodeRef.current,
          });
          void LanMultiplayer.hostSendTo({ clientId, message: welcome });
          if (sessionRef.current) {
            const safe = await sanitizeForViewer(sessionRef.current, existing.session_player_id ?? null, false);
            void LanMultiplayer.hostSendTo({
              clientId,
              message: JSON.stringify({
                type: "session_snapshot",
                session: safe,
                selfPlayerId: existing.session_player_id ?? null,
              }),
            });
          }
          return;
        }

        if (roomKeyRef.current && suppliedKey !== roomKeyRef.current) {
          const suppliedCode = String(msg.code || "").toUpperCase();
          if (!suppliedCode || suppliedCode !== roomCodeRef.current) {
            void LanMultiplayer.hostSendTo({
              clientId,
              message: JSON.stringify({ type: "error", message: "Wrong room code or key. Scan the host QR code or check the 6-character code." }),
            });
            return;
          }
        }

        if (roomLockedRef.current) {
          void LanMultiplayer.hostSendTo({
            clientId,
            message: JSON.stringify({ type: "error", message: "This room is locked by the host." }),
          });
          return;
        }

        const newId = `lp_${crypto.randomUUID().slice(0, 8)}`;
        const token = generateSecretKey();
        const newPlayer: LobbyPlayer = {
          id: newId,
          clientId,
          display_name: name,
          age: ageVal,
          age_band: ageBandFromAge(ageVal),
          adult_verified: adultVerified && ageVal !== null && ageVal >= 18,
          is_host: false,
          is_ready: true,
          connected: true,
          reconnect_token: token,
        };
        const next = [...lobbyRef.current, newPlayer];
        const nextMaturity = computeLobbyMaxMaturity(next);
        setLobbyPlayers(next);
        broadcastLobby(next, roomLockedRef.current, nextMaturity);
        void LanMultiplayer.hostSendTo({
          clientId,
          message: JSON.stringify({
            type: "joined",
            playerId: newId,
            sessionPlayerId: null,
            reconnectToken: token,
            roomName: roomNameRef.current,
            code: roomCodeRef.current,
          }),
        });
        return;
      }

      const sender = lobbyRef.current.find((p) => p.clientId === clientId);
      if (!sender) return;

      if (type === "ready") {
        const next = lobbyRef.current.map((p) =>
          p.id === sender.id ? { ...p, is_ready: Boolean(msg.ready) } : p
        );
        setLobbyPlayers(next);
        broadcastLobby(next);
        return;
      }

      if (type === "action") {
        const actionType = String(msg.actionType || "");
        const payload = (msg.payload as Record<string, unknown>) || {};
        const key = String(msg.idempotencyKey || crypto.randomUUID());
        const err = await executeHostAction(
          actionType,
          payload,
          sender.session_player_id ?? null,
          key,
          false
        );
        if (err) {
          void LanMultiplayer.hostSendTo({
            clientId,
            message: JSON.stringify({ type: "error", message: err }),
          });
        }
      }
    },
    [broadcastLobby, executeHostAction]
  );

  // Send JSON to host from a joining phone (native bridge on Android, WebSocket on browser).
  const sendToHost = useCallback((obj: Record<string, unknown>) => {
    const raw = JSON.stringify(obj);
    if (NATIVE) {
      void LanMultiplayer.clientSend({ message: raw });
    } else if (webWsRef.current && webWsRef.current.readyState === WebSocket.OPEN) {
      webWsRef.current.send(raw);
    }
  }, []);

  // Handle incoming message on JOINER from the host.
  const handleJoinerMessage = useCallback((raw: string) => {
    let msg: Record<string, unknown>;
    try {
      msg = JSON.parse(raw);
    } catch {
      return;
    }
    const type = String(msg.type || "");
    if (type === "joined") {
      setError(null);
      setConnState("connected");
      const target = joinTargetRef.current;
      if (target && msg.reconnectToken) {
        saveLanReconnect({
          host: target.host,
          port: target.port,
          code: target.code,
          key: target.key,
          token: String(msg.reconnectToken),
          name: myName || "Player",
          age: parsedAge,
          adultVerified: myAdultVerified,
        });
      }
      setRoomName(String(msg.roomName || "After Hours Room"));
      setRoomCode(String(msg.code || ""));
      if (msg.sessionPlayerId) setSelfPlayerId(String(msg.sessionPlayerId));
      setScreen((prev) => (prev === "playing" ? "playing" : "join_lobby"));
    } else if (type === "lobby_state") {
      setLobbyPlayers((msg.players as LobbyPlayer[]) || []);
      setRoomLocked(Boolean(msg.locked));
      if (msg.maturity) setMaturityMode(msg.maturity as MaturityMode);
      setRoomName(String(msg.roomName || "After Hours Room"));
    } else if (type === "session_snapshot") {
      if (msg.selfPlayerId) setSelfPlayerId(String(msg.selfPlayerId));
      setSession(msg.session as GameSessionSnapshot);
      setError(null);
      setScreen("playing");
    } else if (type === "kicked") {
      clearLanReconnect();
      setError(String(msg.reason || "You were removed by the host."));
      setScreen("join_browse");
    } else if (type === "error") {
      setError(String(msg.message || "Something went wrong."));
    }
  }, [myName, parsedAge, myAdultVerified]);

  // Subscribe to native Capacitor LanMultiplayer events once.
  useEffect(() => {
    if (!NATIVE) return;
    const handles: { remove: () => Promise<void> }[] = [];
    let cancelled = false;

    const bind = async () => {
      const h1 = await LanMultiplayer.addListener("roomFound", (data) => {
        const room = data as unknown as DiscoveredRoom;
        setDiscovered((prev) => {
          const rest = prev.filter((r) => r.serviceName !== room.serviceName);
          return [...rest, room];
        });
      });
      const h2 = await LanMultiplayer.addListener("roomLost", (data) => {
        const svc = String(data.serviceName || "");
        setDiscovered((prev) => prev.filter((r) => r.serviceName !== svc));
      });
      const h3 = await LanMultiplayer.addListener("clientMessage", (data) => {
        void handleHostClientMessage(String(data.clientId || ""), String(data.message || ""));
      });
      const h4 = await LanMultiplayer.addListener("clientDisconnected", (data) => {
        const cid = String(data.clientId || "");
        if (!cid) return;
        const next = lobbyRef.current.map((p) => (p.clientId === cid ? { ...p, connected: false } : p));
        setLobbyPlayers(next);
        broadcastLobby(next);
      });
      const h5 = await LanMultiplayer.addListener("serverMessage", (data) => {
        handleJoinerMessage(String(data.message || ""));
      });
      const h6 = await LanMultiplayer.addListener("clientState", (data) => {
        const st = String(data.state || "");
        if (st === "connected") {
          setConnState("connected");
          const saved = loadLanReconnect();
          const target = joinTargetRef.current;
          sendToHost({
            type: "join",
            code: target?.code || saved?.code || "",
            key: target?.key || saved?.key || "",
            reconnectToken: saved?.token || "",
            name: (myName || saved?.name || "Player").trim(),
            age: parsedAge,
            adultVerified: myAdultVerified,
          });
        } else if (st === "disconnected") {
          setConnState("reconnecting");
          const target = joinTargetRef.current;
          if (target && !cancelled) {
            if (reconnectTimerRef.current) clearTimeout(reconnectTimerRef.current);
            reconnectTimerRef.current = setTimeout(() => {
              void LanMultiplayer.clientConnect({ host: target.host, port: target.port });
            }, 2500);
          }
        }
      });
      const h7 = await LanMultiplayer.addListener("networkError", (data) => {
        setError(String(data.message || "Network problem."));
      });
      handles.push(h1, h2, h3, h4, h5, h6, h7);
    };
    void bind();

    return () => {
      cancelled = true;
      if (reconnectTimerRef.current) clearTimeout(reconnectTimerRef.current);
      handles.forEach((h) => void h.remove());
    };
  }, [handleHostClientMessage, handleJoinerMessage, broadcastLobby, sendToHost, myName, parsedAge, myAdultVerified]);

  // Clean up server/discovery when leaving page completely.
  useEffect(() => {
    return () => {
      if (NATIVE) {
        void LanMultiplayer.discoverStop();
      }
      webWsRef.current?.close();
    };
  }, []);

  const createRoom = async () => {
    setError(null);
    const name = myName.trim() || "Host";
    const code = generateRoomCode();
    const key = generateSecretKey();
    setRoomCode(code);
    setRoomKey(key);
    setIsHost(true);
    setRoomLocked(false);
    const hostPlayer: LobbyPlayer = {
      id: `lp_host_${crypto.randomUUID().slice(0, 6)}`,
      display_name: name,
      age: parsedAge,
      age_band: hostAgeBand,
      adult_verified: myAdultVerified && parsedAge !== null && parsedAge >= 18,
      is_host: true,
      is_ready: true,
      connected: true,
    };
    setLobbyPlayers([hostPlayer]);

    if (NATIVE) {
      try {
        const res = await LanMultiplayer.hostStart({
          code,
          roomName: roomName.trim() || "After Hours Party",
          playerCount: 1,
          maturity: hostPlayer.adult_verified ? "adult" : hostAgeBand === "teen" ? "teen" : "normal",
          locked: false,
        });
        setHostIp(res.primaryIp || "");
        setHostPort(res.port || 45877);
        setScreen("host_lobby");
        if (!res.primaryIp) {
          setError("No Wi-Fi or hotspot IP detected. Turn on a hotspot or connect to Wi-Fi first.");
        }
      } catch (err) {
        setError((err as Error).message || "Could not start room on this phone.");
      }
    } else {
      // Browser/dev mode: fallback notice — real local server hosting runs inside the Android APK.
      setHostIp(window.location.hostname || "localhost");
      setHostPort(8000);
      setScreen("host_lobby");
      setStatusMsg("To host completely offline on a hotspot, use the After Hours Android app.");
    }
  };

  const openJoinBrowse = async () => {
    setError(null);
    setIsHost(false);
    setDiscovered([]);
    setScreen("join_browse");
    if (NATIVE) {
      try {
        await LanMultiplayer.discoverStart();
      } catch {
        // Manual join remains available.
      }
    }
  };

  const connectToRoom = async (host: string, port: number, code: string, key: string) => {
    if (!myName.trim()) {
      setError("Enter your name first.");
      return;
    }
    setError(null);
    setConnState("reconnecting");
    joinTargetRef.current = { host, port, code, key };
    if (NATIVE) {
      try {
        await LanMultiplayer.discoverStop();
        await LanMultiplayer.clientConnect({ host, port });
      } catch (err) {
        setError((err as Error).message || "Could not connect.");
      }
    } else {
      try {
        webWsRef.current?.close();
        const ws = new WebSocket(`ws://${host}:${port}/ws`);
        webWsRef.current = ws;
        ws.onopen = () => {
          setConnState("connected");
          ws.send(
            JSON.stringify({
              type: "join",
              code,
              key,
              name: myName.trim(),
              age: parsedAge,
              adultVerified: myAdultVerified,
            })
          );
        };
        ws.onmessage = (ev) => handleJoinerMessage(String(ev.data));
        ws.onerror = () => setError("Could not connect to the host phone. Check Wi-Fi or hotspot.");
        ws.onclose = () => setConnState("reconnecting");
      } catch {
        setError("Could not open connection to the host.");
      }
    }
  };

  const startHostGame = useMutation({
    mutationFn: async () => {
      const players = lobbyRef.current.filter((p) => p.connected || p.is_host);
      if (players.length < 2) throw new Error("Wait for at least 1 friend to join before starting.");
      const safeMaturity = computeLobbyMaxMaturity(players);
      const effectiveMaturity: MaturityMode =
        (["normal", "teen", "adult"] as MaturityMode[]).indexOf(maturityMode) >
        (["normal", "teen", "adult"] as MaturityMode[]).indexOf(safeMaturity)
          ? safeMaturity
          : maturityMode;

      // Create real PlayerProfiles for each lobby player so age & safety rules apply natively!
      const profileIds: string[] = [];
      const playerMap = new Map<string, string>();
      for (const p of players) {
        const created = await apiFetch<{ id: string }>("/players/", {
          method: "POST",
          body: JSON.stringify({
            display_name: p.display_name,
            age: p.age,
            adult_verified: p.adult_verified,
          }),
        });
        profileIds.push(created.id);
        playerMap.set(p.id, created.id);
      }

      const eligibleGames = selectedGames.filter((slug) => {
        const def = games.find((g) => g.slug === slug);
        return !def || players.length >= def.min_players;
      });
      if (eligibleGames.length === 0) throw new Error("Pick at least one game for this group size.");

      const draft = await apiFetch<GameSessionSnapshot>("/sessions/", {
        method: "POST",
        body: JSON.stringify({
          player_ids: profileIds,
          maturity_mode: effectiveMaturity,
          selected_games: eligibleGames,
          rotation_mode: eligibleGames.length === 1 ? "single" : "random",
          round_limit: roundLimit,
          device_mode: "multi_device",
          mood_mode: moodMode,
          selected_moods: moodMode === "surprise" ? [] : moods,
          moods: moodMode === "surprise" ? [] : moods,
          max_intensity: effectiveMaturity === "adult" ? 5 : 3,
        }),
      });
      const started = await apiFetch<GameSessionSnapshot>(`/sessions/${draft.id}/start/`, {
        method: "POST",
      });

      // Bind each lobby player to their authoritative SessionPlayer ID.
      const updatedLobby = lobbyRef.current.map((p) => {
        const sourceId = playerMap.get(p.id);
        const match = started.players.find((sp) => sp.source_profile_id === sourceId);
        return match ? { ...p, session_player_id: match.id } : p;
      });
      setLobbyPlayers(updatedLobby);
      lobbyRef.current = updatedLobby;
      const hostSp = updatedLobby.find((p) => p.is_host)?.session_player_id ?? null;
      setSelfPlayerId(hostSp);
      processedKeysRef.current.clear();
      await broadcastSession(started);
      setScreen("playing");
    },
    onError: (err: Error) => setError(err.message),
  });

  const handleCloseRoom = async () => {
    if (NATIVE) {
      await LanMultiplayer.hostStop();
      await LanMultiplayer.discoverStop();
      await LanMultiplayer.clientDisconnect();
    }
    webWsRef.current?.close();
    joinTargetRef.current = null;
    clearLanReconnect();
    setSession(null);
    setScreen("choose");
  };

  if (screen === "playing" && session) {
    return (
      <GameplayStage
        session={session}
        selfPlayerId={selfPlayerId}
        isHost={isHost}
        connectionState={isHost ? "connected" : connState}
        errorMessage={error}
        onAction={(actionType, payload, actorId) => {
          const idKey = crypto.randomUUID();
          if (isHost) {
            void executeHostAction(actionType, payload || {}, actorId ?? selfPlayerId, idKey, true).then((err) => {
              if (err) setError(err);
            });
          } else {
            sendToHost({
              type: "action",
              actionType,
              payload: payload || {},
              idempotencyKey: idKey,
            });
          }
        }}
        onSkip={() => {
          if (isHost) void executeHostAction("skip", {}, selfPlayerId, crypto.randomUUID(), true);
        }}
        onDecline={
          isHost ? () => void executeHostAction("decline", {}, selfPlayerId, crypto.randomUUID(), true) : undefined
        }
        onPause={isHost ? () => void executeHostAction("pause", {}, selfPlayerId, crypto.randomUUID(), true) : undefined}
        onResume={isHost ? () => void executeHostAction("resume", {}, selfPlayerId, crypto.randomUUID(), true) : undefined}
        onFinish={
          isHost
            ? () => void executeHostAction("finish", {}, selfPlayerId, crypto.randomUUID(), true)
            : () => void handleCloseRoom()
        }
        onReplay={isHost ? () => startHostGame.mutate() : undefined}
      />
    );
  }

  return (
    <AppShell>
      {scannerOpen && (
        <QrScanner
          onClose={() => setScannerOpen(false)}
          onScan={(val) => {
            setScannerOpen(false);
            const inv = parseInviteUrl(val);
            if (!inv) {
              setError("That QR code is not an After Hours room.");
              return;
            }
            void connectToRoom(inv.ip, inv.port, inv.code, inv.key);
          }}
        />
      )}

      <div className="mx-auto max-w-2xl space-y-6">
        <header className="flex items-center gap-3">
          <Link href="/home" aria-label="Back to Home" className="tap flex h-11 w-11 items-center justify-center rounded-full bg-raised">
            <ArrowLeft className="h-5 w-5" />
          </Link>
          <div>
            <h1 className="text-3xl font-extrabold leading-tight sm:text-4xl">Multi Phone</h1>
            <p className="text-sm font-semibold text-soft">Same Wi-Fi or mobile hotspot · No internet needed</p>
          </div>
        </header>

        {error && <Notice>{error}</Notice>}
        {statusMsg && <Notice tone="info">{statusMsg}</Notice>}

        {screen === "choose" && (
          <div className="space-y-5">
            <section className="space-y-3 rounded-3xl bg-surface p-5">
              <h2 className="text-lg font-extrabold">Your player info</h2>
              <div className="grid grid-cols-[1fr_7rem] gap-2">
                <input
                  aria-label="Your name"
                  value={myName}
                  onChange={(e) => setMyName(e.target.value)}
                  placeholder="Your name"
                  maxLength={32}
                  className={fieldClass}
                />
                <input
                  aria-label="Your age"
                  type="number"
                  inputMode="numeric"
                  min={5}
                  max={120}
                  value={myAge}
                  onChange={(e) => setMyAge(e.target.value)}
                  placeholder="Age"
                  className={fieldClass}
                />
              </div>
              {parsedAge !== null && parsedAge >= 18 && (
                <label className="flex cursor-pointer items-center gap-2.5 text-sm font-semibold">
                  <input
                    type="checkbox"
                    checked={myAdultVerified}
                    onChange={(e) => setMyAdultVerified(e.target.checked)}
                    className="h-5 w-5 accent-[var(--brand)]"
                  />
                  I am 18+ and okay with Adult Mode questions
                </label>
              )}
            </section>

            <div className="grid gap-3 sm:grid-cols-2">
              <button
                type="button"
                onClick={createRoom}
                className="lip flex flex-col items-start gap-2 rounded-3xl bg-brand p-6 text-left text-onbrand"
              >
                <Crown className="h-8 w-8" aria-hidden />
                <span className="text-2xl font-extrabold [font-family:var(--font-display)]">Create Room</span>
                <span className="text-sm font-bold opacity-90">Host the game on this phone</span>
              </button>

              <button
                type="button"
                onClick={openJoinBrowse}
                className="lip flex flex-col items-start gap-2 rounded-3xl bg-raised p-6 text-left text-ink"
              >
                <UserPlus className="h-8 w-8 text-ok" aria-hidden />
                <span className="text-2xl font-extrabold [font-family:var(--font-display)]">Join Room</span>
                <span className="text-sm font-bold text-soft">Scan QR, pick a room, or enter IP</span>
              </button>
            </div>

            <div className="rounded-3xl bg-surface p-4 text-sm text-soft">
              <p className="font-extrabold text-ink">Quick tip for hotspots</p>
              <p className="mt-1">
                One phone turns on its mobile hotspot, and all other phones join it. No mobile data or internet is required.
              </p>
            </div>
          </div>
        )}

        {screen === "host_lobby" && (
          <div className="space-y-5">
            <section className="space-y-4 rounded-3xl bg-surface p-5 text-center">
              <div className="flex items-center justify-between gap-2">
                <span className="inline-flex items-center gap-1.5 rounded-full bg-ok/15 px-3 py-1 text-xs font-extrabold text-ok">
                  <Wifi className="h-3.5 w-3.5" aria-hidden /> Hosting locally
                </span>
                <div className="flex gap-1.5">
                  <Button
                    variant="ghost"
                    onClick={() => {
                      const next = !roomLocked;
                      setRoomLocked(next);
                      broadcastLobby(lobbyPlayers, next);
                    }}
                  >
                    {roomLocked ? <Lock className="h-4 w-4" /> : <Unlock className="h-4 w-4" />}
                    {roomLocked ? "Locked" : "Lock"}
                  </Button>
                  <Button variant="ghost" onClick={handleCloseRoom}>
                    Close
                  </Button>
                </div>
              </div>

              <div>
                <p className="text-xs font-bold uppercase tracking-widest text-soft">Room Code</p>
                <p className="text-5xl font-black tracking-[0.22em] text-brand [font-family:var(--font-display)]">
                  {roomCode}
                </p>
              </div>

              {inviteUrl && (
                <div className="inline-block rounded-3xl bg-white p-3.5 shadow">
                  <QRCodeSVG value={inviteUrl} size={172} />
                </div>
              )}

              <p className="text-sm font-semibold text-soft">
                Friends open After Hours → <strong>Multi Phone</strong> → <strong>Join Room</strong>
              </p>

              <details className="rounded-2xl bg-raised p-3 text-left text-xs">
                <summary className="cursor-pointer font-extrabold">Manual join details (if auto-find doesn&apos;t show)</summary>
                <div className="mt-2 space-y-2 font-mono">
                  <p>
                    IP: <strong>{hostIp || "unavailable"}</strong> · Port: <strong>{hostPort}</strong>
                  </p>
                  <p className="break-all">Key: {roomKey}</p>
                  {inviteUrl && (
                    <Button
                      variant="secondary"
                      className="w-full font-sans"
                      onClick={() => navigator.clipboard?.writeText(inviteUrl)}
                    >
                      <Copy className="h-4 w-4" aria-hidden /> Copy invite link
                    </Button>
                  )}
                </div>
              </details>
            </section>

            <section className="space-y-3 rounded-3xl bg-surface p-5">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-extrabold">Players ({lobbyPlayers.length})</h2>
                <span className="rounded-full bg-raised px-3 py-1 text-xs font-bold capitalize">
                  Max: {maxAllowedMaturity}
                </span>
              </div>
              <ul className="space-y-2">
                {lobbyPlayers.map((p) => (
                  <li key={p.id} className="flex items-center gap-3 rounded-2xl bg-raised px-3.5 py-2.5">
                    <Avatar name={p.display_name} size={40} ringColor={playerColor(p.display_name)} />
                    <div className="min-w-0 flex-1">
                      <p className="flex items-center gap-1.5 font-extrabold">
                        <span className="truncate">{p.display_name}</span>
                        {p.is_host && <Crown className="h-4 w-4 shrink-0 text-sun" aria-label="Host" />}
                      </p>
                      <p className="text-xs font-semibold text-soft capitalize">
                        {p.age_band} · {p.connected ? (p.is_ready ? "Ready" : "Joining") : "Disconnected"}
                      </p>
                    </div>
                    {p.connected ? (
                      <Check className={cx("h-5 w-5", p.is_ready ? "text-ok" : "text-soft")} />
                    ) : (
                      <WifiOff className="h-5 w-5 text-danger" />
                    )}
                    {!p.is_host && (
                      <IconButton
                        label={`Remove ${p.display_name}`}
                        variant="ghost"
                        onClick={() => {
                          if (p.clientId && NATIVE) {
                            void LanMultiplayer.hostKick({ clientId: p.clientId, reason: "Removed by host." });
                          }
                          const next = lobbyPlayers.filter((x) => x.id !== p.id);
                          setLobbyPlayers(next);
                          broadcastLobby(next);
                        }}
                      >
                        <UserX className="h-4 w-4 text-danger" />
                      </IconButton>
                    )}
                  </li>
                ))}
              </ul>
            </section>

            <section className="space-y-4 rounded-3xl bg-surface p-5">
              <h2 className="text-lg font-extrabold">Game setup</h2>
              <div className="grid grid-cols-3 gap-2">
                {(["normal", "teen", "adult"] as MaturityMode[]).map((m) => {
                  const locked =
                    (["normal", "teen", "adult"] as MaturityMode[]).indexOf(m) >
                    (["normal", "teen", "adult"] as MaturityMode[]).indexOf(maxAllowedMaturity);
                  return (
                    <button
                      key={m}
                      type="button"
                      disabled={locked}
                      onClick={() => {
                        setMaturityMode(m);
                        broadcastLobby(lobbyPlayers, roomLocked, m);
                      }}
                      className={cx(
                        "tap min-h-14 rounded-2xl text-sm font-extrabold capitalize disabled:opacity-35",
                        maturityMode === m ? "bg-ink text-bg" : "bg-raised"
                      )}
                    >
                      {m}
                    </button>
                  );
                })}
              </div>
              {maxAllowedMaturity !== "adult" && (
                <p className="inline-flex items-center gap-1.5 text-xs font-semibold text-sun">
                  <ShieldAlert className="h-4 w-4 shrink-0" aria-hidden />
                  Maturity is capped at {maxAllowedMaturity} so every player stays safe.
                </p>
              )}

              <div className="flex flex-wrap gap-2">
                {[5, 10, 15, null].map((cap) => (
                  <Chip key={String(cap)} selected={roundLimit === cap} onClick={() => setRoundLimit(cap)}>
                    {cap ? `${cap} rounds` : "No limit"}
                  </Chip>
                ))}
              </div>

              <div className="grid grid-cols-3 gap-2">
                {(["single", "mix", "surprise"] as MoodMode[]).map((mm) => (
                  <Chip key={mm} selected={moodMode === mm} onClick={() => setMoodMode(mm)} className="justify-center capitalize">
                    {mm}
                  </Chip>
                ))}
              </div>
              {moodMode !== "surprise" && (
                <MoodGrid
                  moods={MOOD_CATALOGUE}
                  selected={moods}
                  isLocked={(m) => m.adultOnly && maturityMode !== "adult"}
                  onPick={(id) =>
                    setMoods((prev) =>
                      moodMode === "single"
                        ? [id]
                        : prev.includes(id)
                          ? prev.length > 1
                            ? prev.filter((x) => x !== id)
                            : prev
                          : [...prev, id]
                    )
                  }
                  idle="bg-raised/60"
                />
              )}

              <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3">
                {games.map((g) => {
                  const tooFew = lobbyPlayers.length < g.min_players;
                  const on = selectedGames.includes(g.slug) && !tooFew;
                  return (
                    <button
                      key={g.slug}
                      type="button"
                      disabled={tooFew}
                      onClick={() =>
                        setSelectedGames((prev) =>
                          prev.includes(g.slug) ? prev.filter((x) => x !== g.slug) : [...prev, g.slug]
                        )
                      }
                      className={cx(
                        "tap flex items-center gap-2.5 rounded-2xl p-2.5 text-left disabled:opacity-40",
                        on ? "bg-raised ring-2 ring-brand" : "bg-bg/40"
                      )}
                    >
                      <GameEmblem slug={g.slug} size="sm" />
                      <span className="min-w-0 text-xs font-extrabold leading-tight">
                        <span className="block truncate">{g.name}</span>
                        <span className="text-[10px] font-semibold text-soft">
                          {tooFew ? `Needs ${g.min_players}+` : gameTheme(g.slug).hook}
                        </span>
                      </span>
                    </button>
                  );
                })}
              </div>
            </section>

            <div className="action-bar">
              <Button
                size="lg"
                className="w-full"
                disabled={lobbyPlayers.length < 2 || startHostGame.isPending || selectedGames.length === 0}
                onClick={() => startHostGame.mutate()}
              >
                <Play className="h-5 w-5 fill-current" aria-hidden />
                {startHostGame.isPending
                  ? "Starting…"
                  : lobbyPlayers.length < 2
                    ? "Waiting for friends…"
                    : `Start Party (${lobbyPlayers.length} players)`}
              </Button>
            </div>
          </div>
        )}

        {screen === "join_browse" && (
          <div className="space-y-5">
            <section className="space-y-3 rounded-3xl bg-surface p-5">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-extrabold">Nearby rooms</h2>
                <Button variant="ghost" onClick={openJoinBrowse}>
                  <RefreshCw className="h-4 w-4" aria-hidden /> Scan
                </Button>
              </div>
              {discovered.length === 0 ? (
                <p className="rounded-2xl bg-raised p-4 text-sm text-soft">
                  Searching your Wi-Fi / hotspot for open rooms… Make sure the host opened <strong>Create Room</strong>.
                </p>
              ) : (
                <ul className="space-y-2">
                  {discovered.map((r) => (
                    <li key={r.serviceName}>
                      <button
                        type="button"
                        onClick={() => void connectToRoom(r.host, r.port, r.code, manualKey || r.code)}
                        className="lip flex w-full items-center justify-between gap-3 rounded-2xl bg-raised p-4 text-left"
                      >
                        <div>
                          <p className="font-extrabold">{r.roomName}</p>
                          <p className="text-xs font-semibold text-soft">
                            Code {r.code} · {r.playerCount} players · <span className="capitalize">{r.maturity}</span>
                          </p>
                        </div>
                        <span className="rounded-full bg-brand px-4 py-1.5 text-xs font-black text-onbrand">Join</span>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </section>

            <Button size="lg" className="w-full" onClick={() => setScannerOpen(true)}>
              <QrCode className="h-5 w-5" aria-hidden /> Scan Host QR Code
            </Button>

            <section className="space-y-3 rounded-3xl bg-surface p-5">
              <h2 className="text-lg font-extrabold">Manual join</h2>
              <p className="text-xs text-soft">Paste the host&apos;s invite link, or type their IP address and port (e.g. `192.168.43.1:45877`).</p>
              <input
                aria-label="Invite link or host IP"
                value={manualInput}
                onChange={(e) => setManualInput(e.target.value)}
                placeholder="afterhours://join?... or 192.168.43.1:45877"
                className={fieldClass}
              />
              <input
                aria-label="Room key"
                value={manualKey}
                onChange={(e) => setManualKey(e.target.value)}
                placeholder="Room key (optional if in invite link)"
                className={fieldClass}
              />
              <Button
                variant="secondary"
                className="w-full"
                disabled={!manualInput.trim()}
                onClick={() => {
                  const inv = parseInviteUrl(manualInput);
                  if (!inv) {
                    setError("Enter a valid invite link or IP:port address.");
                    return;
                  }
                  void connectToRoom(inv.ip, inv.port, inv.code, inv.key || manualKey.trim());
                }}
              >
                Connect
              </Button>
            </section>

            <div className="rounded-3xl bg-surface p-4 text-xs text-soft">
              <p className="font-extrabold text-ink">Can&apos;t see the room?</p>
              <ul className="mt-1 list-disc space-y-1 pl-4">
                <li>Make sure every phone is on the exact same Wi-Fi or hotspot.</li>
                <li>Some public Wi-Fi routers block phones from talking to each other. Use a mobile hotspot instead.</li>
                <li>If auto-scan stays empty, scan the QR code or use Manual join above.</li>
              </ul>
            </div>
          </div>
        )}

        {screen === "join_lobby" && (
          <div className="space-y-5">
            <section className="space-y-3 rounded-3xl bg-surface p-5 text-center">
              <span className={cx("inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-extrabold", connState === "connected" ? "bg-ok/15 text-ok" : "bg-sun/15 text-sun")}>
                {connState === "connected" ? <Wifi className="h-3.5 w-3.5" /> : <WifiOff className="h-3.5 w-3.5" />}
                {connState === "connected" ? "Connected to host" : "Reconnecting…"}
              </span>
              <h2 className="text-3xl font-extrabold">{roomName}</h2>
              <p className="text-sm font-bold tracking-[0.2em] text-brand">ROOM {roomCode}</p>
              <p className="text-sm text-soft">Waiting for the host to start the game…</p>
              <Button
                variant={myReady ? "primary" : "secondary"}
                className="w-full"
                onClick={() => {
                  const next = !myReady;
                  setMyReady(next);
                  sendToHost({ type: "ready", ready: next });
                }}
              >
                {myReady ? "Ready to play ✓" : "Tap when you're ready"}
              </Button>
            </section>

            <section className="space-y-2 rounded-3xl bg-surface p-5">
              <h3 className="font-extrabold">In this room ({lobbyPlayers.length})</h3>
              <ul className="space-y-2">
                {lobbyPlayers.map((p) => (
                  <li key={p.id} className="flex items-center gap-3 rounded-2xl bg-raised px-3.5 py-2.5">
                    <Avatar name={p.display_name} size={36} ringColor={playerColor(p.display_name)} />
                    <span className="flex-1 truncate font-bold">{p.display_name}</span>
                    {p.is_host && <Crown className="h-4 w-4 text-sun" />}
                    <span className="text-xs font-bold text-soft">{p.is_ready ? "Ready" : "Waiting"}</span>
                  </li>
                ))}
              </ul>
            </section>

            <Button variant="ghost" className="w-full" onClick={handleCloseRoom}>
              Leave Room
            </Button>
          </div>
        )}
      </div>
    </AppShell>
  );
}
