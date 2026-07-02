"use client";

import type { Match } from "@/types";
import MatchCard from "@/components/match/MatchCard";
import { Radio, CalendarClock, CheckCircle2, type LucideIcon } from "lucide-react";

interface Props {
  title: string;
  icon: "live" | "upcoming" | "finished";
  matches: Match[] | undefined;
  isLoading: boolean;
  isError: boolean;
  emptyText: string;
}

const ICONS: Record<Props["icon"], LucideIcon> = {
  live: Radio,
  upcoming: CalendarClock,
  finished: CheckCircle2,
};

export default function MatchSection({ title, icon, matches, isLoading, isError, emptyText }: Props) {
  const Icon = ICONS[icon];
  const isLive = icon === "live";

  if (!isLoading && !isError && (!matches || matches.length === 0)) return null;

  return (
    <section className="animate-rise">
      <div className="mb-3 flex items-center gap-2">
        <Icon size={16} className={isLive ? "text-live" : "text-pitch-500"} />
        <h2 className="font-display text-lg font-semibold uppercase tracking-wide text-ink">{title}</h2>
        {matches && matches.length > 0 && (
          <span className="rounded-full bg-bg-hover px-2 py-0.5 text-[11px] font-semibold text-ink-faint">
            {matches.length}
          </span>
        )}
      </div>

      {isLoading && <SkeletonGrid />}

      {isError && (
        <p className="rounded-xl border border-border-subtle bg-bg-surface px-4 py-6 text-center text-sm text-ink-faint">
          Couldn&apos;t load {title.toLowerCase()} matches.
        </p>
      )}

      {!isLoading && !isError && matches && matches.length === 0 && (
        <p className="rounded-xl border border-dashed border-border px-4 py-6 text-center text-sm text-ink-faint">
          {emptyText}
        </p>
      )}

      {!isLoading && matches && matches.length > 0 && (
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {matches.map((m) => (
            <MatchCard key={m.id} match={m} />
          ))}
        </div>
      )}
    </section>
  );
}

function SkeletonGrid() {
  return (
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
      {Array.from({ length: 3 }).map((_, i) => (
        <div
          key={i}
          className="h-[120px] animate-pulse rounded-xl border border-border-subtle bg-bg-surface"
        />
      ))}
    </div>
  );
}
