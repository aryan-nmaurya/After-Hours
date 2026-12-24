"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MotionConfig } from "motion/react";
import { useEffect, useState } from "react";
import { ensureWorkspaceReady } from "@/lib/api";
import { setFeedbackPrefs } from "@/lib/feedback";
import { useAppStore } from "@/stores/useAppStore";

export function AppProviders({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 20_000,
            retry: 1,
          },
        },
      })
  );
  const { theme, sound, haptics } = useAppStore();

  useEffect(() => {
    void useAppStore.persist.rehydrate();
  }, []);

  useEffect(() => {
    if (useAppStore.persist.hasHydrated()) document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  useEffect(() => setFeedbackPrefs({ sound, haptics }), [sound, haptics]);

  useEffect(() => {
    // Bootstrap guest workspace + CSRF cookie once; ignore failures when offline
    ensureWorkspaceReady().catch(() => undefined);

    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/sw.js", { scope: "/" }).catch(() => undefined);
    }
  }, []);

  return (
    <QueryClientProvider client={queryClient}>
      <MotionConfig reducedMotion="user">{children}</MotionConfig>
    </QueryClientProvider>
  );
}
