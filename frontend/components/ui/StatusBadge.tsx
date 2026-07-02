import { formatKickoffDate, formatKickoffTime } from "@/lib/format";
import type { Match } from "@/types";
import clsx from "clsx";

export default function StatusBadge({ match }: { match: Match }) {
  switch (match.status) {
    case "LIVE":
      return (
        <span className="inline-flex items-center gap-1.5 rounded-full bg-live-dim px-2.5 py-1 text-xs font-semibold tracking-wide text-live">
          <span className="h-1.5 w-1.5 rounded-full bg-live animate-pulse-live" />
          {match.minute ? `${match.minute}'` : "LIVE"}
        </span>
      );
    case "HALFTIME":
      return (
        <span className="inline-flex items-center gap-1.5 rounded-full bg-live-dim px-2.5 py-1 text-xs font-semibold tracking-wide text-live">
          HT
        </span>
      );
    case "FINISHED":
      return (
        <span className="rounded-full bg-bg-hover px-2.5 py-1 text-xs font-semibold tracking-wide text-ink-muted">
          FT
        </span>
      );
    case "POSTPONED":
      return (
        <span className="rounded-full bg-bg-hover px-2.5 py-1 text-xs font-semibold tracking-wide text-ink-faint">
          Postponed
        </span>
      );
    case "CANCELLED":
      return (
        <span className="rounded-full bg-bg-hover px-2.5 py-1 text-xs font-semibold tracking-wide text-ink-faint">
          Cancelled
        </span>
      );
    case "SUSPENDED":
      return (
        <span className="rounded-full bg-live-dim px-2.5 py-1 text-xs font-semibold tracking-wide text-live">
          Suspended
        </span>
      );
    default:
      return (
        <span className="flex flex-col items-end leading-tight">
          <span className="text-xs font-semibold text-ink">{formatKickoffTime(match.kickoff)}</span>
          <span className={clsx("text-[11px] text-ink-faint")}>{formatKickoffDate(match.kickoff)}</span>
        </span>
      );
  }
}
