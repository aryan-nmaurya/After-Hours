"use client";

import Link from "next/link";
import { AnimatePresence, motion } from "motion/react";
import { X } from "lucide-react";
import { useEffect, useId, useRef, type ButtonHTMLAttributes, type ComponentProps, type ReactNode } from "react";
import { useBackHandler } from "@/lib/back";
import { feedback } from "@/lib/feedback";

export function cx(...parts: (string | false | null | undefined)[]): string {
  return parts.filter(Boolean).join(" ");
}

const BUTTON = {
  primary: "lip bg-brand text-onbrand",
  secondary: "lip bg-raised text-ink",
  ghost: "tap bg-transparent text-soft hover:bg-raised",
  danger: "lip bg-danger text-onbrand",
  paper: "lip paper",
  glass: "tap glass hover:brightness-110",
} as const;

type Variant = keyof typeof BUTTON;

export function buttonClass(variant: Variant = "primary", size: "md" | "lg" = "md") {
  return cx(
    "inline-flex select-none items-center justify-center gap-2 rounded-2xl py-2 text-center font-bold leading-tight disabled:opacity-45 disabled:shadow-none",
    size === "lg" ? "min-h-14 px-5 text-lg sm:px-7" : "min-h-12 px-4 text-[15px] sm:px-5",
    BUTTON[variant]
  );
}

export function Button({
  variant = "primary",
  size = "md",
  className,
  onClick,
  type = "button",
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant; size?: "md" | "lg" }) {
  return (
    <button
      type={type}
      className={cx(buttonClass(variant, size), className)}
      onClick={(e) => {
        feedback("tap");
        onClick?.(e);
      }}
      {...props}
    />
  );
}

export function ButtonLink({
  variant = "primary",
  size = "md",
  className,
  ...props
}: ComponentProps<typeof Link> & { variant?: Variant; size?: "md" | "lg" }) {
  return <Link className={cx(buttonClass(variant, size), className)} {...props} />;
}

export function IconButton({
  label,
  className,
  variant = "secondary",
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { label: string; variant?: Variant }) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      className={cx("inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-full disabled:opacity-45", BUTTON[variant], className)}
      {...props}
    />
  );
}

/** A selectable pill. */
export function Chip({ selected, className, ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { selected?: boolean }) {
  return (
    <button
      type="button"
      aria-pressed={selected}
      className={cx(
        "tap inline-flex min-h-11 items-center gap-1.5 rounded-full px-4 text-sm font-semibold disabled:opacity-40",
        selected ? "bg-ink text-bg" : "bg-raised text-ink",
        className
      )}
      {...props}
    />
  );
}

export const fieldClass =
  "min-h-12 w-full rounded-2xl bg-raised px-4 text-base text-ink placeholder:text-soft outline-none";

const AVATAR_COLORS = ["#ff6b95", "#ffc15e", "#4be0a0", "#6fc8ff", "#b794ff", "#ff9466", "#5ee7e0", "#f28bd8"];

/** Consistent accent colour for a player name or id (never used alone to show turn). */
export function playerColor(name: string): string {
  let hash = 0;
  for (const ch of name) hash = (hash * 31 + ch.charCodeAt(0)) >>> 0;
  return AVATAR_COLORS[hash % AVATAR_COLORS.length];
}

/** A player's face: initial on a colour that stays the same everywhere for that name. */
export function Avatar({
  name,
  size = 40,
  className,
  ringColor,
}: {
  name: string;
  size?: number;
  className?: string;
  ringColor?: string;
}) {
  const bg = playerColor(name);
  return (
    <span
      aria-hidden
      className={cx("inline-flex shrink-0 items-center justify-center rounded-full font-extrabold text-[#1b0d2b]", className)}
      style={{
        width: size,
        height: size,
        fontSize: size * 0.44,
        background: bg,
        boxShadow: ringColor ? `0 0 0 3px ${ringColor}` : undefined,
      }}
    >
      {name.trim().charAt(0).toUpperCase() || "?"}
    </span>
  );
}

export function Card({ className, ...props }: ComponentProps<"div">) {
  return <div className={cx("rounded-3xl bg-surface p-5", className)} {...props} />;
}

export function PageTitle({ title, sub, action }: { title: ReactNode; sub?: ReactNode; action?: ReactNode }) {
  return (
    <header className="flex flex-wrap items-end justify-between gap-3">
      <div>
        <h1 className="text-4xl font-extrabold tracking-tight sm:text-5xl">{title}</h1>
        {sub && <p className="mt-1 text-soft">{sub}</p>}
      </div>
      {action}
    </header>
  );
}

export function Notice({ tone = "danger", children }: { tone?: "danger" | "ok" | "info"; children: ReactNode }) {
  return (
    <p
      role={tone === "danger" ? "alert" : "status"}
      className={cx(
        "rounded-2xl bg-raised px-4 py-3 text-sm font-semibold",
        tone === "danger" && "text-danger",
        tone === "ok" && "text-ok"
      )}
    >
      {children}
    </p>
  );
}

export function Skeleton({ className }: { className?: string }) {
  return <div aria-hidden className={cx("animate-pulse rounded-3xl bg-surface", className)} />;
}

export function EmptyState({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="rounded-3xl bg-surface px-6 py-10 text-center">
      <h2 className="text-2xl font-bold">{title}</h2>
      <div className="mt-2 space-y-4 text-soft">{children}</div>
    </div>
  );
}

/** Bottom sheet on phones, centred dialog on wider screens. Esc and the backdrop close it. */
export function Sheet({
  open,
  onClose,
  title,
  children,
}: {
  open: boolean;
  onClose: () => void;
  title: string;
  children: ReactNode;
}) {
  const id = useId();
  const panel = useRef<HTMLDivElement>(null);
  const close = useRef(onClose);
  close.current = onClose;
  useBackHandler(open, onClose);

  useEffect(() => {
    if (!open) return;
    const before = document.activeElement as HTMLElement | null;
    panel.current?.focus();
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && close.current();
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("keydown", onKey);
      before?.focus?.();
    };
  }, [open]);

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          className="fixed inset-0 z-50 flex items-end justify-center bg-black/60 sm:items-center sm:p-6"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.12 }}
          onClick={onClose}
        >
          <motion.div
            ref={panel}
            tabIndex={-1}
            role="dialog"
            aria-modal="true"
            aria-labelledby={id}
            className="safe-b max-h-[85dvh] w-full max-w-md overflow-y-auto rounded-t-[2rem] bg-surface p-5 text-ink outline-none sm:rounded-[2rem]"
            initial={{ y: 40 }}
            animate={{ y: 0 }}
            exit={{ y: 40 }}
            transition={{ type: "spring", stiffness: 500, damping: 40 }}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="mb-4 flex items-center justify-between gap-3">
              <h2 id={id} className="text-2xl font-bold">
                {title}
              </h2>
              <IconButton label="Close" onClick={onClose}>
                <X className="h-5 w-5" />
              </IconButton>
            </div>
            {children}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
