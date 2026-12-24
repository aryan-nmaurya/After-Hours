"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

interface AppUIState {
  theme: "dark" | "light";
  sound: boolean;
  haptics: boolean;
  setTheme: (theme: "dark" | "light") => void;
  toggleTheme: () => void;
  setSound: (sound: boolean) => void;
  setHaptics: (haptics: boolean) => void;
}

/** Key is also read by the inline script in app/layout.tsx to avoid a theme flash. */
export const useAppStore = create<AppUIState>()(
  persist(
    (set) => ({
      theme: "dark",
      sound: true,
      haptics: true,
      setTheme: (theme) => set({ theme }),
      toggleTheme: () => set((s) => ({ theme: s.theme === "dark" ? "light" : "dark" })),
      setSound: (sound) => set({ sound }),
      setHaptics: (haptics) => set({ haptics }),
    }),
    { name: "afterhours_ui", skipHydration: true }
  )
);
