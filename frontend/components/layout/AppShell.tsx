"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Gamepad2, History, Home, Moon, Settings, ShieldCheck, Sun, Users, UsersRound } from "lucide-react";
import { IconButton, cx } from "@/components/ui";
import { useAppStore } from "@/stores/useAppStore";

const NAV = [
  { href: "/home", label: "Home", icon: Home },
  { href: "/games", label: "Games", icon: Gamepad2 },
  { href: "/players", label: "Players", icon: Users },
  { href: "/groups", label: "Groups", icon: UsersRound },
  { href: "/history", label: "History", icon: History },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { theme, toggleTheme } = useAppStore();
  const isActive = (href: string) => pathname === href || pathname.startsWith(`${href}/`);

  return (
    <div className="min-h-dvh bg-bg text-ink">
      <header className="safe-t sticky top-0 z-30 bg-bg/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-5xl items-center justify-between gap-3 px-4 pb-2 sm:px-6">
          <Link href="/home" className="flex min-h-11 items-center gap-2 text-xl font-extrabold tracking-tight [font-family:var(--font-display)]">
            <span aria-hidden className="inline-flex h-8 w-8 rotate-[-8deg] items-center justify-center rounded-xl bg-brand text-onbrand">
              <Moon className="h-4 w-4" />
            </span>
            After Hours
          </Link>

          <nav aria-label="Primary navigation" className="hidden gap-1 md:flex">
            {NAV.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                aria-current={isActive(item.href) ? "page" : undefined}
                className={cx(
                  "tap flex min-h-11 items-center rounded-full px-4 text-sm font-bold",
                  isActive(item.href) ? "bg-ink text-bg" : "text-soft hover:bg-raised"
                )}
              >
                {item.label}
              </Link>
            ))}
          </nav>

          <div className="flex items-center gap-1">
            <IconButton variant="ghost" label="Toggle color theme" onClick={toggleTheme}>
              {theme === "dark" ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
            </IconButton>
            <Link href="/settings" aria-label="Settings" className="tap flex h-11 w-11 items-center justify-center rounded-full text-soft hover:bg-raised">
              <Settings className="h-5 w-5" />
            </Link>
            <Link href="/admin" aria-label="Content Studio" className="tap hidden h-11 w-11 items-center justify-center rounded-full text-soft hover:bg-raised md:flex">
              <ShieldCheck className="h-5 w-5" />
            </Link>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-4 pb-28 pt-4 sm:px-6 md:pb-12">{children}</main>

      <nav aria-label="Mobile navigation" className="safe-b fixed inset-x-0 bottom-0 z-40 bg-surface/95 px-2 pt-1.5 backdrop-blur-md md:hidden">
        <div className="grid grid-cols-5">
          {NAV.map(({ href, label, icon: Icon }) => (
            <Link
              key={href}
              href={href}
              aria-current={isActive(href) ? "page" : undefined}
              className={cx("tap flex min-h-12 flex-col items-center justify-center rounded-2xl text-[11px] font-bold", isActive(href) ? "text-brand" : "text-soft")}
            >
              <Icon className="mb-0.5 h-5 w-5" />
              {label}
            </Link>
          ))}
        </div>
      </nav>
    </div>
  );
}
