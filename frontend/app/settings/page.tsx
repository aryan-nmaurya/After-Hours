"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Download, Moon, Sun, Trash2, UserCheck } from "lucide-react";
import { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { apiFetch } from "@/lib/api";
import { clearOfflineStorage } from "@/lib/offline-db";
import { UserAccount } from "@/lib/types";
import { useAppStore } from "@/stores/useAppStore";

export default function SettingsPage() {
  const qc = useQueryClient();
  const { theme, setTheme, soundEnabled, setSoundEnabled, hapticsEnabled, setHapticsEnabled } =
    useAppStore();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [statusMsg, setStatusMsg] = useState("");

  const { data: account } = useQuery({
    queryKey: ["me"],
    queryFn: () => apiFetch<UserAccount>("/auth/me/"),
  });

  const upgradeAccount = useMutation({
    mutationFn: () =>
      apiFetch<UserAccount>("/auth/register/", {
        method: "POST",
        body: JSON.stringify({ email, password, display_name: displayName || undefined }),
      }),
    onSuccess: () => {
      setStatusMsg("Account saved! Your players and groups are now linked.");
      setPassword("");
      qc.invalidateQueries({ queryKey: ["me"] });
    },
    onError: (err: Error) => setStatusMsg(err.message),
  });

  const deleteAccount = useMutation({
    mutationFn: async () => {
      await apiFetch("/auth/account/", { method: "DELETE" });
      await clearOfflineStorage();
    },
    onSuccess: () => {
      setStatusMsg("All workspace and offline data permanently deleted.");
      qc.clear();
    },
  });

  const handleExport = async () => {
    const data = await apiFetch("/auth/export/");
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "afterhours-export.json";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <AppShell>
      <div className="max-w-2xl space-y-6">
        <div>
          <h1 className="font-[family-name:var(--font-display)] text-2xl sm:text-3xl font-bold">
            Settings &amp; Privacy
          </h1>
          <p className="text-sm text-[var(--text-secondary)] mt-1">
            Customize theme, audio/haptics, or manage your workspace data.
          </p>
        </div>

        {/* Appearance & Preferences */}
        <section className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 space-y-4">
          <h2 className="font-[family-name:var(--font-display)] font-bold text-lg">Experience</h2>
          <div className="grid grid-cols-2 gap-3">
            <button
              type="button"
              onClick={() => setTheme("dark")}
              className={`min-h-[48px] rounded-xl border flex items-center justify-center gap-2 text-sm font-medium ${
                theme === "dark"
                  ? "border-violet-400 bg-violet-500/20"
                  : "border-[var(--border-subtle)] bg-[var(--bg-elevated)]"
              }`}
            >
              <Moon className="h-4 w-4" /> Dark Lounge
            </button>
            <button
              type="button"
              onClick={() => setTheme("light")}
              className={`min-h-[48px] rounded-xl border flex items-center justify-center gap-2 text-sm font-medium ${
                theme === "light"
                  ? "border-amber-400 bg-amber-500/20"
                  : "border-[var(--border-subtle)] bg-[var(--bg-elevated)]"
              }`}
            >
              <Sun className="h-4 w-4" /> Light Studio
            </button>
          </div>


          <div className="flex flex-col sm:flex-row gap-3">
            <label className="flex-1 flex items-center gap-3 rounded-xl border border-[var(--border-subtle)] p-3 min-h-[44px] cursor-pointer">
              <input
                type="checkbox"
                checked={soundEnabled}
                onChange={(e) => setSoundEnabled(e.target.checked)}
                className="h-4 w-4 accent-violet-500"
              />
              <span className="text-sm">Timer &amp; Reveal Chimes</span>
            </label>
            <label className="flex-1 flex items-center gap-3 rounded-xl border border-[var(--border-subtle)] p-3 min-h-[44px] cursor-pointer">
              <input
                type="checkbox"
                checked={hapticsEnabled}
                onChange={(e) => setHapticsEnabled(e.target.checked)}
                className="h-4 w-4 accent-violet-500"
              />
              <span className="text-sm">Mobile Haptics</span>
            </label>
          </div>
        </section>

        {/* Account Upgrade */}
        <section className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 space-y-4">
          <h2 className="font-[family-name:var(--font-display)] font-bold text-lg flex items-center gap-2">
            <UserCheck className="h-5 w-5 text-teal-400" />
            {account?.is_guest_account ? "Save Your Guest Workspace" : "Account Connected"}
          </h2>
          {account && !account.is_guest_account ? (
            <p className="text-sm text-teal-300">Signed in as {account.email}</p>
          ) : (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                upgradeAccount.mutate();
              }}
              className="space-y-3"
            >
              <input
                type="text"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                placeholder="Host name"
                className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-sm min-h-[44px]"
              />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="Email address"
                className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-sm min-h-[44px]"
              />
              <input
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Password (min 8 characters)"
                className="w-full rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-sm min-h-[44px]"
              />
              <button
                type="submit"
                className="min-h-[44px] px-5 rounded-xl bg-teal-600 hover:bg-teal-500 text-white text-sm font-semibold"
              >
                Save Account
              </button>
            </form>
          )}
          {statusMsg && <p className="text-xs text-violet-300">{statusMsg}</p>}
        </section>

        {/* Export & Delete */}
        <section className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 flex flex-wrap gap-3">
          <button
            type="button"
            onClick={handleExport}
            className="min-h-[44px] px-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-sm font-medium flex items-center gap-2"
          >
            <Download className="h-4 w-4" />
            Export My Data (JSON)
          </button>
          <button
            type="button"
            onClick={() => deleteAccount.mutate()}
            className="min-h-[44px] px-4 rounded-xl border border-rose-500/40 bg-rose-500/10 text-rose-300 text-sm font-medium flex items-center gap-2"
          >
            <Trash2 className="h-4 w-4" />
            Delete Workspace &amp; Offline Data
          </button>
        </section>
      </div>
    </AppShell>
  );
}
