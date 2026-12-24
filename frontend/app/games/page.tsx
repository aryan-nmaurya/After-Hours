"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { Users } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { PageTitle } from "@/components/ui";
import { fieldStyle, gameTheme } from "@/features/games/theme";
import { listOfflineGameDefinitions } from "@/features/games/registry";
import { apiFetch } from "@/lib/api";
import { GameDefinition } from "@/lib/types";

export default function GamesPage() {
  const { data: games = [] } = useQuery({
    queryKey: ["games"],
    queryFn: () => apiFetch<GameDefinition[]>("/games/"),
    placeholderData: listOfflineGameDefinitions(),
  });

  return (
    <AppShell>
      <div className="space-y-6">
        <PageTitle title="Game Library" sub="Twelve games. Tap one to set it up." />
        <ul className="grid gap-4 md:grid-cols-2">
          {games.map((g) => {
            const theme = gameTheme(g.slug);
            const Icon = theme.icon;
            return (
              <li key={g.slug}>
                <Link href={`/setup?game=${g.slug}`} className="lip field relative block h-full overflow-hidden rounded-[2rem] p-5" style={fieldStyle(g.slug)}>
                  <Icon aria-hidden className="absolute -right-4 -top-4 h-32 w-32 rotate-12 opacity-20" />
                  <h2 className="relative text-3xl font-extrabold">{g.name}</h2>
                  <p className="relative mt-1 font-extrabold">{theme.hook}</p>
                  <p className="relative mt-2 max-w-sm text-sm font-medium opacity-90">{g.description}</p>
                  <p className="glass relative mt-4 inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-bold">
                    <Users className="h-3.5 w-3.5" aria-hidden /> {g.min_players}–{g.max_players} players
                  </p>
                </Link>
              </li>
            );
          })}
        </ul>
      </div>
    </AppShell>
  );
}
