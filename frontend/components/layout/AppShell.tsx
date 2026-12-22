"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Flame,
  Gamepad2,
  History,
  Home,
  Moon,
  Settings,
  ShieldCheck,
  Sun,
  Users,
  UsersRound,
} from "lucide-react";
import { useAppStore } from "@/stores/useAppStore";

const MOBILE_NAV = [
  { href: "/home", label: "Home", icon: Home },
  { href: "/games", label: "Games", icon: Gamepad2 },
  { href: "/players", label: "Players", icon: Users },
  { href: "/history", label: "History", icon: History },
];

const DESKTOP_NAV = [
  { href: "/home", label: "Home", icon: Home },
  { href: "/setup", label: "New Session", icon: Flame },
  { href: "/games", label: "Game Library", icon: Gamepad2 },
  { href: "/players", label: "Players", icon: Users },
  { href: "/groups", label: "Saved Groups", icon: UsersRound },
  { href: "/history", label: "History", icon: History },
  { href: "/settings", label: "Settings", icon: Settings },
  { href: "/admin", label: "Content Studio", icon: ShieldCheck },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { theme, toggleTheme } = useAppStore();

  return (
    <div className="min-h-dvh flex flex-col md:flex-row bg-[var(--bg-canvas)] text-[var(--text-primary)]">
      {/* Desktop Left Sidebar */}
      <aside
        aria-label="Primary navigation"
        className="hidden md:flex md:w-64 md:flex-col md:fixed md:inset-y-0 border-r border-[var(--border-subtle)] bg-[var(--bg-surface)] px-4 py-6 justify-between"
      >
        <div className="space-y-6">
          <Link href="/home" className="flex items-center gap-3 px-2 min-h-[44px]">
            <span className="h-10 w-10 rounded-2xl bg-gradient-to-br from-violet-500 to-pink-500 flex items-center justify-center shadow-lg shadow-violet-500/25">
              <Moon className="h-5 w-5 text-white" />
            </span>
            <div>
              <span className="font-[family-name:var(--font-display)] font-bold text-lg tracking-tight block leading-none">
                After Hours
              </span>
              <span className="text-xs text-[var(--text-secondary)]">Social Party Platform</span>
            </div>
          </Link>

          <nav className="space-y-1">
            {DESKTOP_NAV.map((item) => {
              const Icon = item.icon;
              const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center gap-3 px-3 py-2.5 rounded-xl min-h-[44px] text-sm font-medium transition-colors ${
                    active
                      ? "bg-violet-500/18 text-violet-300 border border-violet-500/40"
                      : "text-[var(--text-secondary)] hover:bg-[var(--bg-elevated)] hover:text-[var(--text-primary)]"
                  }`}
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>
        </div>

        <button
          type="button"
          onClick={toggleTheme}
          aria-label="Toggle color theme"
          className="flex items-center justify-between px-3 py-2.5 rounded-xl min-h-[44px] border border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-sm font-medium hover:border-violet-500/50 transition-colors"
        >
          <span>{theme === "dark" ? "Dark Lounge" : "Light Studio"}</span>
          {theme === "dark" ? (
            <Moon className="h-4 w-4 text-violet-400" />
          ) : (
            <Sun className="h-4 w-4 text-amber-500" />
          )}
        </button>
      </aside>

      {/* Mobile Top Header */}
      <header className="md:hidden sticky top-0 z-30 flex items-center justify-between px-4 py-3 border-b border-[var(--border-subtle)] bg-[var(--bg-canvas)]/90 backdrop-blur-md">
        <Link href="/home" className="flex items-center gap-2.5 min-h-[44px]">
          <span className="h-8 w-8 rounded-xl bg-gradient-to-br from-violet-500 to-pink-500 flex items-center justify-center">
            <Moon className="h-4 w-4 text-white" />
          </span>
          <span className="font-[family-name:var(--font-display)] font-bold text-base tracking-tight">
            After Hours
          </span>
        </Link>

        <div className="flex items-center gap-2">
          <Link
            href="/groups"
            aria-label="Saved groups"
            className="min-h-[44px] min-w-[44px] flex items-center justify-center rounded-xl bg-[var(--bg-surface)] border border-[var(--border-subtle)]"
          >
            <UsersRound className="h-4 w-4" />
          </Link>
          <Link
            href="/settings"
            aria-label="Settings"
            className="min-h-[44px] min-w-[44px] flex items-center justify-center rounded-xl bg-[var(--bg-surface)] border border-[var(--border-subtle)]"
          >
            <Settings className="h-4 w-4" />
          </Link>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 md:pl-64 pb-24 md:pb-10">
        <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8 py-6">{children}</div>
      </main>

      {/* Mobile Bottom Tab Bar */}
      <nav
        aria-label="Mobile navigation"
        className="md:hidden fixed bottom-0 inset-x-0 z-40 border-t border-[var(--border-subtle)] bg-[var(--bg-surface)]/95 backdrop-blur-md pb-[env(safe-area-inset-bottom)]"
      >
        <div className="grid grid-cols-4 gap-1 px-2 py-1.5">
          {MOBILE_NAV.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex flex-col items-center justify-center min-h-[48px] rounded-xl text-[11px] font-medium transition-colors ${
                  active ? "text-violet-400 bg-violet-500/12" : "text-[var(--text-secondary)]"
                }`}
              >
                <Icon className="h-5 w-5 mb-0.5" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </div>
      </nav>
    </div>
  );
}
