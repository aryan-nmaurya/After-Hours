"use client";

import { X } from "lucide-react";
import { useState } from "react";
import { Avatar, Chip, IconButton, cx } from "@/components/ui";
import { shortNames } from "@/lib/names";
import type { RelationshipType } from "@/lib/types";

/** `label` reads from `a` to `b`: "parent_child" means `a` is the parent. */
export interface Connection {
  a: string;
  b: string;
  label: RelationshipType;
}

export const pairKey = (a: string, b: string) => (a < b ? `${a}:${b}` : `${b}:${a}`);

/** The same connection, read from the other person. */
export function labelFrom(connection: Connection, person: string): RelationshipType {
  if (connection.a === person) return connection.label;
  if (connection.label === "parent_child") return "child_parent";
  if (connection.label === "child_parent") return "parent_child";
  return connection.label;
}

const LABELS: Record<RelationshipType, string> = {
  friends: "Friends",
  best_friends: "Best friends",
  partners: "Couple",
  spouses: "Married",
  siblings: "Siblings",
  parent_child: "Parent and child",
  child_parent: "Parent and child",
  relatives: "Relatives",
  colleagues: "Colleagues",
  acquaintances: "Acquaintances",
  unspecified: "Not saying",
};

function describe(label: RelationshipType, a: string, b: string) {
  if (label === "parent_child") return `${a} is ${b}'s parent`;
  if (label === "child_parent") return `${b} is ${a}'s parent`;
  return LABELS[label];
}

const CHOICES: RelationshipType[] = ["friends", "best_friends", "partners", "spouses", "siblings", "relatives", "colleagues"];

interface Person {
  id: string;
  display_name: string;
}

/** Tap two faces, then say how they know each other. Both names stay in full view. */
export function RelationshipPicker({
  players,
  connections,
  labelFor,
  onSet,
  onRemove,
  busy = false,
}: {
  players: Person[];
  /** Pairs worth listing under the picker. */
  connections: Connection[];
  labelFor: (a: string, b: string) => RelationshipType;
  onSet: (connection: Connection) => void;
  onRemove: (connection: Connection) => void;
  busy?: boolean;
}) {
  const [tapped, setTapped] = useState<string[]>([]);
  const names = shortNames(players);
  const full = Object.fromEntries(players.map((p) => [p.id, p.display_name]));
  // With only two people there is nothing to choose.
  const picked = players.length === 2 ? players.map((p) => p.id) : tapped.filter((id) => id in full);
  const [a, b] = picked;
  const current = a && b ? labelFor(a, b) : null;

  const set = (from: string, to: string, label: RelationshipType) => {
    onSet({ a: from, b: to, label });
    setTapped([]);
  };

  return (
    <div className="space-y-3">
      {players.length > 2 && (
        <>
          <p className="text-sm font-bold">{a && !b ? `Now tap who ${names[a]} is connected to` : "Tap two people"}</p>
          <div className="flex flex-wrap gap-2">
            {players.map((p) => (
              <button
                key={p.id}
                type="button"
                aria-pressed={picked.includes(p.id)}
                aria-label={`Connect ${p.display_name}`}
                onClick={() => setTapped((prev) => (prev.includes(p.id) ? prev.filter((x) => x !== p.id) : [...prev.slice(-1), p.id]))}
                className={cx("tap flex min-w-[4.75rem] max-w-32 flex-col items-center gap-1 rounded-2xl px-2 py-2", picked.includes(p.id) ? "bg-raised ring-4 ring-brand" : "bg-surface")}
              >
                <Avatar name={p.display_name} size={44} />
                <span className="w-full break-words px-1 text-xs font-bold leading-tight">{names[p.id]}</span>
              </button>
            ))}
          </div>
        </>
      )}

      {a && b && (
        <div className="rounded-3xl bg-raised p-4" role="group" aria-label={`${names[a]} and ${names[b]}`}>
          <p className="mb-3 flex flex-wrap items-center justify-center gap-2 text-xl font-extrabold">
            <Avatar name={full[a]} size={36} />
            {names[a]}
            <span className="text-soft">and</span>
            <Avatar name={full[b]} size={36} />
            {names[b]}
          </p>
          <div className="flex flex-wrap justify-center gap-2">
            {CHOICES.map((choice) => (
              <Chip key={choice} selected={current === choice} disabled={busy} onClick={() => set(a, b, choice)} className={current === choice ? "" : "!bg-surface"}>
                {LABELS[choice]}
              </Chip>
            ))}
            {(
              [
                [a, b, current === "parent_child"],
                [b, a, current === "child_parent"],
              ] as const
            ).map(([parent, child, on]) => (
              <Chip key={parent} selected={on} disabled={busy} onClick={() => set(parent, child, "parent_child")} className={on ? "" : "!bg-surface"}>
                {names[parent]} is the parent
              </Chip>
            ))}
          </div>
        </div>
      )}

      {connections.length > 0 && (
        <ul className="space-y-2" aria-label="Saved connections">
          {connections.map((c) => (
            <li key={pairKey(c.a, c.b)} className="flex items-center gap-3 rounded-2xl bg-surface py-2 pl-3 pr-1">
              <span className="flex shrink-0 -space-x-2">
                {[c.a, c.b].map((id) => (
                  <Avatar key={id} name={full[id] ?? "?"} size={32} className="ring-2 ring-surface" />
                ))}
              </span>
              <span className="min-w-0 flex-1">
                <span className="block font-extrabold leading-tight">
                  {names[c.a]} and {names[c.b]}
                </span>
                <span className="text-sm text-soft">{describe(c.label, names[c.a], names[c.b])}</span>
              </span>
              <IconButton variant="ghost" label={`Forget ${names[c.a]} and ${names[c.b]}`} disabled={busy} onClick={() => onRemove(c)}>
                <X className="h-4 w-4" />
              </IconButton>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
