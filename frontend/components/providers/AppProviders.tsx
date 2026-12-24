"use client";

import { App as CapacitorApp } from "@capacitor/app";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MotionConfig } from "motion/react";
import { useEffect, useState } from "react";
import { apiFetch, ensureWorkspaceReady } from "@/lib/api";
import { handleBack } from "@/lib/back";
import { setFeedbackPrefs } from "@/lib/feedback";
import { NATIVE } from "@/lib/platform";
import { useKeyboard } from "@/lib/useKeyboard";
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
  useKeyboard();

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

    // Fetch what the next screens need while the browser is idle, so they open with data.
    const idle = window.requestIdleCallback ?? ((run: () => void) => window.setTimeout(run, 200));
    idle(() => {
      for (const key of ["games", "players", "groups", "history"]) {
        void queryClient.prefetchQuery({ queryKey: [key], queryFn: () => apiFetch(`/${key}/`) });
      }
    });

    // In development the worker would serve stale code.
    if (!NATIVE && "serviceWorker" in navigator && process.env.NODE_ENV === "production") {
      navigator.serviceWorker.register("/sw.js", { scope: "/" }).catch(() => undefined);
    }
  }, [queryClient]);

  useEffect(() => {
    if (!NATIVE) return;
    // Android's back button goes back a screen, and leaves the app from the first one.
    const listener = CapacitorApp.addListener("backButton", ({ canGoBack }) => {
      if (handleBack()) return;
      if (canGoBack && !window.location.pathname.startsWith("/home")) window.history.back();
      else void CapacitorApp.exitApp();
    });
    return () => {
      void listener.then((l) => l.remove());
    };
  }, []);

  return (
    <QueryClientProvider client={queryClient}>
      <MotionConfig reducedMotion="user">{children}</MotionConfig>
    </QueryClientProvider>
  );
}
