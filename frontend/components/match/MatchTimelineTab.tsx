"use client";

import type { Match, MatchEvent } from "@/types";
import { useMatchEvents } from "@/hooks/useMatches";

interface Props {
  match: Match;
}

const EVENT_ICON: Record<string, string> = {
  GOAL: "⚽",
  YELLOW_CARD: "🟨",
  RED_CARD: "🟥",
  SUBSTITUTION: "🔄",
};

const EVENT_LABEL: Record<string, string> = {
  GOAL: "Goal",
  YELLOW_CARD: "Yellow Card",
  RED_CARD: "Red Card",
  SUBSTITUTION: "Substitution",
};

function EventRow({ event, homeTeamName }: { event: MatchEvent; homeTeamName: string }) {
  const isHome = event.team === "home";
  const icon = EVENT_ICON[event.type] ?? "•";

  return (
    <div className={`flex items-center gap-3 py-3 ${isHome ? "flex-row" : "flex-row-reverse"}`}>
      {/* Minute bubble */}
      <div className="w-10 shrink-0 text-center">
        <span className="rounded-full bg-bg-hover px-2 py-0.5 text-[11px] font-bold tabular-nums text-ink-faint">
          {event.minute}&apos;
        </span>
      </div>

      {/* Center icon */}
      <div className="relative flex w-8 shrink-0 items-center justify-center">
        <div className="absolute inset-y-0 left-1/2 w-px -translate-x-1/2 bg-border-subtle" />
        <span className="relative z-10 rounded-full bg-bg-surface p-1 text-sm leading-none shadow-card ring-1 ring-border-subtle">
          {icon}
        </span>
      </div>

      {/* Event info */}
      <div className={`min-w-0 flex-1 ${isHome ? "text-left" : "text-right"}`}>
        <p className="truncate text-sm font-semibold text-ink">{event.player}</p>
        {event.type === "SUBSTITUTION" && event.assist && (
          <p className="truncate text-[11px] text-ink-faint">↑ {event.player} ↓ {event.assist}</p>
        )}
        {event.type === "GOAL" && event.assist && (
          <p className="truncate text-[11px] text-ink-faint">Assist: {event.assist}</p>
        )}
        <p className="text-[11px] text-ink-faint">{EVENT_LABEL[event.type]}</p>
      </div>
    </div>
  );
}

function Divider({ label }: { label: string }) {
  return (
    <div className="flex items-center gap-2 py-2">
      <div className="h-px flex-1 bg-border-subtle" />
      <span className="rounded-full bg-bg-hover px-2.5 py-0.5 text-[10px] font-bold uppercase tracking-wider text-ink-faint">
        {label}
      </span>
      <div className="h-px flex-1 bg-border-subtle" />
    </div>
  );
}

export default function MatchTimelineTab({ match }: Props) {
  const { data: events, isLoading, isError } = useMatchEvents(match.id, match.status);

  if (match.status === "SCHEDULED") {
    return (
      <div className="rounded-xl border border-dashed border-border px-6 py-12 text-center">
        <p className="text-sm text-ink-faint">Timeline available once the match kicks off.</p>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="space-y-3">
        {[1, 2, 3].map((i) => (
          <div key={i} className="h-12 animate-pulse rounded-xl bg-bg-surface" />
        ))}
      </div>
    );
  }

  if (isError || !events) {
    return (
      <p className="text-center text-sm text-ink-faint">Could not load timeline.</p>
    );
  }

  if (events.length === 0) {
    return (
      <div className="rounded-xl border border-dashed border-border px-6 py-12 text-center">
        <p className="text-sm text-ink-faint">No events yet.</p>
      </div>
    );
  }

  // Split by halftime (minute 45)
  const firstHalf = events.filter((e) => e.minute <= 45);
  const secondHalf = events.filter((e) => e.minute > 45);

  const homeTeamName = match.home_team?.name ?? "Home";

  return (
    <div className="mx-auto max-w-lg">
      {/* Team headers */}
      <div className="mb-2 flex justify-between text-[11px] font-bold uppercase tracking-wider text-ink-faint">
        <span>{match.home_team?.short_name ?? match.home_team?.name ?? "Home"}</span>
        <span>{match.away_team?.short_name ?? match.away_team?.name ?? "Away"}</span>
      </div>

      {firstHalf.length > 0 && (
        <>
          <Divider label="1st Half" />
          {firstHalf.map((e, i) => (
            <EventRow key={`1h-${i}`} event={e} homeTeamName={homeTeamName} />
          ))}
        </>
      )}

      {secondHalf.length > 0 && (
        <>
          <Divider label="2nd Half" />
          {secondHalf.map((e, i) => (
            <EventRow key={`2h-${i}`} event={e} homeTeamName={homeTeamName} />
          ))}
        </>
      )}

      {match.status === "FINISHED" && (
        <Divider label="Full Time" />
      )}
    </div>
  );
}
