import { registerPlugin, type PluginListenerHandle } from "@capacitor/core";
import { Engine } from "@/lib/engine";
import { NATIVE } from "@/lib/platform";
import type { GameSessionSnapshot, MaturityMode } from "@/lib/types";

export interface DiscoveredRoom {
  serviceName: string;
  host: string;
  port: number;
  code: string;
  roomName: string;
  playerCount: number;
  maturity: string;
  locked: boolean;
}

export interface LanNetworkInfo {
  ips: string[];
  primaryIp: string;
}

export interface LanHostStartResult {
  port: number;
  primaryIp: string;
  ips: string[];
}

export interface LanInvite {
  ip: string;
  port: number;
  code: string;
  key: string;
}

export interface LobbyPlayer {
  id: string;
  clientId?: string;
  display_name: string;
  age: number | null;
  age_band: "child" | "teen" | "adult" | "unknown";
  adult_verified: boolean;
  is_host: boolean;
  is_ready: boolean;
  connected: boolean;
  session_player_id?: string | null;
  reconnect_token?: string;
}

export const LanMultiplayer = registerPlugin<{
  getNetworkInfo(): Promise<LanNetworkInfo>;
  hostStart(options: {
    code: string;
    roomName: string;
    playerCount: number;
    maturity: string;
    locked: boolean;
  }): Promise<LanHostStartResult>;
  hostUpdateInfo(options: {
    code: string;
    roomName: string;
    playerCount: number;
    maturity: string;
    locked: boolean;
  }): Promise<void>;
  hostSendTo(options: { clientId: string; message: string }): Promise<void>;
  hostBroadcast(options: { message: string }): Promise<void>;
  hostKick(options: { clientId: string; reason: string }): Promise<void>;
  hostStop(): Promise<void>;
  discoverStart(): Promise<void>;
  discoverStop(): Promise<void>;
  clientConnect(options: { host: string; port: number }): Promise<void>;
  clientSend(options: { message: string }): Promise<void>;
  clientDisconnect(): Promise<void>;
  addListener(eventName: string, listenerFunc: (data: Record<string, unknown>) => void): Promise<PluginListenerHandle>;
}>("LanMultiplayer");

export function generateRoomCode(): string {
  const alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  const bytes = new Uint8Array(6);
  crypto.getRandomValues(bytes);
  return Array.from(bytes, (b) => alphabet[b % alphabet.length]).join("");
}

export function generateSecretKey(): string {
  const bytes = new Uint8Array(18);
  crypto.getRandomValues(bytes);
  return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
}

export function buildInviteUrl(invite: LanInvite): string {
  const params = new URLSearchParams({
    ip: invite.ip,
    port: String(invite.port),
    code: invite.code,
    k: invite.key,
  });
  return `afterhours://join?${params.toString()}`;
}

export function parseInviteUrl(raw: string): LanInvite | null {
  const text = raw.trim();
  if (!text) return null;
  try {
    const normalized = text.startsWith("afterhours://") ? text.replace("afterhours://", "http://local/") : text;
    if (normalized.startsWith("http")) {
      const url = new URL(normalized);
      const ip = url.searchParams.get("ip") || "";
      const port = Number(url.searchParams.get("port") || "45877");
      const code = (url.searchParams.get("code") || "").toUpperCase();
      const key = url.searchParams.get("k") || "";
      if (ip && port > 0 && port <= 65535 && code) {
        return { ip, port, code, key };
      }
    }
  } catch {
    // Try ip:port fallback below.
  }
  const match = text.match(/^([0-9.]+)(?::(\d{2,5}))?(?:\s+([A-Za-z0-9]{4,8}))?$/);
  if (match) {
    return {
      ip: match[1],
      port: Number(match[2] || "45877"),
      code: (match[3] || "").toUpperCase(),
      key: "",
    };
  }
  return null;
}

export function ageBandFromAge(age: number | null): "child" | "teen" | "adult" | "unknown" {
  if (age === null || Number.isNaN(age)) return "unknown";
  if (age < 13) return "child";
  if (age < 18) return "teen";
  return "adult";
}

export function computeLobbyMaxMaturity(players: LobbyPlayer[]): MaturityMode {
  if (players.length === 0) return "normal";
  if (players.some((p) => p.age_band === "child" || p.age_band === "unknown")) return "normal";
  if (players.some((p) => p.age_band === "teen" || !p.adult_verified)) return "teen";
  return "adult";
}

/**
 * Strip unrevealed secret answers and votes before sending a GameSession snapshot to any viewer.
 * Mirrors backend/apps/multiplayer/lan_filter.py on-device so private state never leaks.
 */
export async function sanitizeForViewer(
  snapshot: GameSessionSnapshot,
  viewerPlayerId: string | null,
  isHost: boolean
): Promise<GameSessionSnapshot> {
  if (NATIVE) {
    try {
      const res = await Engine.lanSanitize({
        snapshot: JSON.stringify(snapshot),
        viewerPlayerId: viewerPlayerId || "",
        isHost,
      });
      return JSON.parse(res.snapshot) as GameSessionSnapshot;
    } catch {
      // Fall through to identical client-side sanitizer.
    }
  }
  const copy = JSON.parse(JSON.stringify(snapshot)) as GameSessionSnapshot;
  const rnd = copy.current_round;
  if (!rnd) return copy;
  const pub = rnd.public_state as Record<string, unknown>;
  delete (rnd as unknown as Record<string, unknown>).private_state;
  if (rnd.status !== "REVEAL" && pub) {
    if (rnd.game_slug === "two_truths_and_a_lie") {
      delete pub.lie_index;
    } else if (rnd.game_slug === "friendship_test") {
      delete pub.secret_answer;
      delete pub.guesses;
      delete pub.matched_player_ids;
    } else if (rnd.game_slug === "wrong_answers_only") {
      delete pub.submissions;
    } else if (rnd.game_slug === "never_have_i_ever") {
      delete pub.responses;
      delete pub.have_count;
      delete pub.never_count;
      delete pub.pass_count;
    } else if (rnd.game_slug === "most_likely_to") {
      delete pub.votes;
      delete pub.tally;
      delete pub.winner_ids;
    } else if (rnd.game_slug === "would_you_rather") {
      delete pub.choices;
      delete pub.pct_a;
      delete pub.pct_b;
    }
  }
  return copy;
}

export function saveLanReconnect(data: { host: string; port: number; code: string; key: string; token: string; name: string; age: number | null; adultVerified: boolean }) {
  try {
    sessionStorage.setItem("ah_lan_reconnect", JSON.stringify(data));
  } catch {
    // Ignore storage errors.
  }
}

export function loadLanReconnect(): { host: string; port: number; code: string; key: string; token: string; name: string; age: number | null; adultVerified: boolean } | null {
  try {
    const raw = sessionStorage.getItem("ah_lan_reconnect");
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function clearLanReconnect() {
  try {
    sessionStorage.removeItem("ah_lan_reconnect");
  } catch {
    // Ignore.
  }
}
