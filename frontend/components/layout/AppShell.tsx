"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef } from "react";
import { Gamepad2, History, Home, Moon, Settings, ShieldCheck, Sun, Users, UsersRound } from "lucide-react";
import { IconButton, cx } from "@/components/ui";
import { NATIVE } from "@/lib/platform";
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
  const tabBar = useRef<HTMLElement>(null);

  // Its height depends on the phone's system bars and text size, so measure it instead of guessing.
  useEffect(() => {
    const nav = tabBar.current;
    if (!nav) return;
    const root = document.documentElement.style;
    const observer = new ResizeObserver(() => root.setProperty("--tabbar-height", `${nav.offsetHeight}px`));
    observer.observe(nav);
    return () => {
      observer.disconnect();
      root.removeProperty("--tabbar-height"); // screens without a tab bar use the whole height
    };
  }, []);

  const isActive = (href: string) => pathname === href || pathname.startsWith(`${href}/`);

  return (
    <div className="min-h-dvh bg-bg text-ink">
      <header className="safe-t sticky top-0 z-30 bg-bg/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-5xl items-center justify-between gap-3 px-4 pb-2 sm:px-6">
          <Link href="/home" className="flex min-h-11 items-center gap-2 text-xl font-extrabold tracking-tight [font-family:var(--font-display)]">
            <Image src="/icons/icon-192.png" alt="" width={36} height={36} unoptimized className="h-9 w-9" />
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
            {!NATIVE && (
<Link href="/admin" aria-label="Content Studio" className="tap hidden h-11 w-11 items-center justify-center rounded-full text-soft hover:bg-raised md:flex">
              <ShieldCheck className="h-5 w-5" />
            </Link>
)}
          </div>
        </div>
      </header>

      <main className="page-in mx-auto max-w-5xl px-4 pb-[calc(var(--tabbar-height,0px)+2.5rem)] pt-4 sm:px-6 md:pb-12">{children}</main>

      <nav ref={tabBar} aria-label="Mobile navigation" className="tab-bar safe-b fixed inset-x-0 bottom-0 z-40 bg-surface/95 px-2 pt-1.5 backdrop-blur-md md:hidden">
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
