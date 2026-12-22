"use client";

import { create } from "zustand";

interface AppUIState {
  theme: "dark" | "light";
  soundEnabled: boolean;
  hapticsEnabled: boolean;
  setTheme: (theme: "dark" | "light") => void;
  toggleTheme: () => void;
  setSoundEnabled: (enabled: boolean) => void;
  setHapticsEnabled: (enabled: boolean) => void;
}

export const useAppStore = create<AppUIState>((set) => ({
  theme: "dark",
  soundEnabled: true,
  hapticsEnabled: true,
  setTheme: (theme) => {
    if (typeof document !== "undefined") {
      document.documentElement.setAttribute("data-theme", theme);
    }
    set({ theme });
  },
  toggleTheme: () =>
    set((state) => {
      const next = state.theme === "dark" ? "light" : "dark";
      if (typeof document !== "undefined") {
        document.documentElement.setAttribute("data-theme", next);
      }
      return { theme: next };
    }),
  setSoundEnabled: (soundEnabled) => set({ soundEnabled }),
  setHapticsEnabled: (hapticsEnabled) => set({ hapticsEnabled }),
}));
