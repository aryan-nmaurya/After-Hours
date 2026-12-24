"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Download, Moon, ShieldCheck, Sun, Trash2 } from "lucide-react";
import { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { Button, ButtonLink, Card, Chip, Notice, PageTitle, Sheet, fieldClass } from "@/components/ui";
import { apiFetch, resetWorkspace } from "@/lib/api";
import { feedback } from "@/lib/feedback";
import { NATIVE } from "@/lib/platform";
import { clearOfflineStorage } from "@/lib/offline-db";
import { UserAccount } from "@/lib/types";
import { useAppStore } from "@/stores/useAppStore";

export default function SettingsPage() {
  const qc = useQueryClient();
  const { theme, setTheme, sound, setSound, haptics, setHaptics } = useAppStore();
  const [mode, setMode] = useState<"register" | "login">("register");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [status, setStatus] = useState<{ ok: boolean; text: string } | null>(null);
  const [confirming, setConfirming] = useState(false);

  const { data: account } = useQuery({ queryKey: ["me"], queryFn: () => apiFetch<UserAccount>("/auth/me/") });

  const signIn = useMutation({
    mutationFn: () =>
      apiFetch(mode === "register" ? "/auth/register/" : "/auth/login/", {
        method: "POST",
        body: JSON.stringify({ email, password, ...(mode === "register" && displayName ? { display_name: displayName } : {}) }),
      }),
    onSuccess: () => {
      setStatus({ ok: true, text: mode === "register" ? "Saved. Your players and groups are linked to this account." : "Signed in." });
      setPassword("");
      qc.invalidateQueries();
    },
    onError: (err: Error) => setStatus({ ok: false, text: err.message }),
  });

  const deleteAccount = useMutation({
    mutationFn: async () => {
      await apiFetch("/auth/account/", { method: "DELETE" });
      await clearOfflineStorage();
    },
    onSuccess: () => {
      setConfirming(false);
      resetWorkspace();
      qc.clear();
      setStatus({ ok: true, text: "Everything was deleted." });
    },
    onError: (err: Error) => {
      setConfirming(false);
      setStatus({ ok: false, text: err.message });
    },
  });

  const exportData = async () => {
    try {
      const data = await apiFetch("/auth/export/");
      const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = "afterhours-export.json";
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setStatus({ ok: false, text: (err as Error).message });
    }
  };

  return (
    <AppShell>
      <div className="mx-auto max-w-xl space-y-5">
        <PageTitle title="Settings" />
        {status && <Notice tone={status.ok ? "ok" : "danger"}>{status.text}</Notice>}

        <Card className="space-y-4">
          <h2 className="text-xl font-bold">Look and feel</h2>
          <div className="flex gap-2">
            <Chip selected={theme === "dark"} onClick={() => setTheme("dark")} className="flex-1 justify-center">
              <Moon className="h-4 w-4" aria-hidden /> Dark
            </Chip>
            <Chip selected={theme === "light"} onClick={() => setTheme("light")} className="flex-1 justify-center">
              <Sun className="h-4 w-4" aria-hidden /> Light
            </Chip>
          </div>
          <div className="flex gap-2">
            <Chip
              selected={sound}
              onClick={() => {
                setSound(!sound);
                if (!sound) setTimeout(() => feedback("lock"), 0);
              }}
              className="flex-1 justify-center"
            >
              Sound {sound ? "on" : "off"}
            </Chip>
            <Chip
              selected={haptics}
              onClick={() => {
                setHaptics(!haptics);
                if (!haptics) setTimeout(() => feedback("lock"), 0);
              }}
              className="flex-1 justify-center"
            >
              Vibration {haptics ? "on" : "off"}
            </Chip>
          </div>
        </Card>

        {NATIVE ? (
          <Card>
            <h2 className="text-xl font-bold">Offline app</h2>
            <p className="text-soft">Everything stays on this phone. Playing from several phones or on a TV needs the web version.</p>
          </Card>
        ) : (
        <Card className="space-y-3">
          {account && !account.is_guest_account ? (
            <>
              <h2 className="text-xl font-bold">Account</h2>
              <p className="text-soft">Signed in as {account.email}</p>
            </>
          ) : (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                signIn.mutate();
              }}
              className="space-y-3"
            >
              <h2 className="text-xl font-bold">{mode === "register" ? "Keep your players" : "Sign in"}</h2>
              {mode === "register" && <input value={displayName} onChange={(e) => setDisplayName(e.target.value)} placeholder="Your name" aria-label="Your name" className={fieldClass} />}
              <input type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email address" aria-label="Email address" className={fieldClass} />
              <input
                type="password"
                required
                minLength={8}
                autoComplete={mode === "register" ? "new-password" : "current-password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Password (8 characters or more)"
                aria-label="Password"
                className={fieldClass}
              />
              <Button type="submit" className="w-full" disabled={signIn.isPending}>
                {mode === "register" ? "Save Account" : "Sign in"}
              </Button>
              <Button variant="ghost" className="w-full" onClick={() => setMode(mode === "register" ? "login" : "register")}>
                {mode === "register" ? "I already have an account" : "Create an account instead"}
              </Button>
            </form>
          )}
        </Card>
        )}

        <Card className="grid gap-2">
          {!NATIVE && (
<ButtonLink href="/offline" variant="secondary">
            Offline game
          </ButtonLink>
)}
          {account?.is_reviewer && (
            <ButtonLink href="/admin" variant="secondary">
              <ShieldCheck className="h-4 w-4" aria-hidden /> Content Studio
            </ButtonLink>
          )}
          {!NATIVE && (
<Button variant="secondary" onClick={exportData}>
            <Download className="h-4 w-4" aria-hidden /> Export my data
          </Button>
)}
          <Button variant="ghost" className="!text-danger" onClick={() => setConfirming(true)}>
            <Trash2 className="h-4 w-4" aria-hidden /> Delete everything
          </Button>
        </Card>
      </div>

      <Sheet open={confirming} onClose={() => setConfirming(false)} title="Delete everything?">
        <p className="mb-4 text-soft">Your players, groups, history and offline data are removed for good. This cannot be undone.</p>
        <div className="grid gap-2">
          <Button variant="danger" disabled={deleteAccount.isPending} onClick={() => deleteAccount.mutate()}>
            {deleteAccount.isPending ? "Deleting…" : "Delete permanently"}
          </Button>
          <Button variant="secondary" onClick={() => setConfirming(false)}>
            Keep my data
          </Button>
        </div>
      </Sheet>
    </AppShell>
  );
}
