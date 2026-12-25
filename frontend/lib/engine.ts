import { registerPlugin } from "@capacitor/core";

/** The Android side (EnginePlugin.java): the Python game engine, LAN sanitizer, and immersive mode. */
export const Engine = registerPlugin<{
  request(call: { method: string; path: string; body: string }): Promise<{ status: number; body: string }>;
  lanSanitize(call: { snapshot: string; viewerPlayerId: string; isHost: boolean }): Promise<{ snapshot: string }>;
  immersive(options: { on: boolean }): Promise<void>;
}>("Engine");
