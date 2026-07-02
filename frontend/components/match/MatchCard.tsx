import Link from "next/link";
import { MapPin } from "lucide-react";
import type { Match } from "@/types";
import TeamCrest from "@/components/ui/TeamCrest";
import StatusBadge from "@/components/ui/StatusBadge";
import AnimatedScore from "@/components/ui/AnimatedScore";
import clsx from "clsx";

export default function MatchCard({ match }: { match: Match }) {
  const isLive = match.status === "LIVE" || match.status === "HALFTIME";
  const hasScore = match.score_home !== null && match.score_away !== null;
  const homeWon = match.winner === "HOME_TEAM";
  const awayWon = match.winner === "AWAY_TEAM";

  return (
    <Link
      href={`/match/${match.id}`}
      className={clsx(
        "group block rounded-xl border bg-bg-surface px-4 py-3.5 shadow-card transition-all duration-200",
        "hover:-translate-y-0.5 hover:border-pitch-500/40 hover:bg-bg-raised",
        isLive ? "border-live/25" : "border-border-subtle",
      )}
    >
      <div className="flex items-center justify-between gap-3">
        <div className="min-w-0 flex-1 space-y-2">
          <TeamRow team={match.home_team} score={match.score_home} highlight={homeWon} hasScore={hasScore} />
          <TeamRow team={match.away_team} score={match.score_away} highlight={awayWon} hasScore={hasScore} />
        </div>

        <div className="flex shrink-0 flex-col items-end gap-2">
          <StatusBadge match={match} />
        </div>
      </div>

      {match.venue && (
        <div className="mt-3 flex items-center gap-1 border-t border-border-subtle pt-2.5 text-[11px] text-ink-faint">
          <MapPin size={11} className="shrink-0" />
          <span className="truncate">{match.venue}</span>
          {match.group && <span className="ml-auto shrink-0 font-medium text-ink-faint">{match.group}</span>}
        </div>
      )}
    </Link>
  );
}

function TeamRow({
  team,
  score,
  highlight,
  hasScore,
}: {
  team: Match["home_team"];
  score: number | null;
  highlight: boolean;
  hasScore: boolean;
}) {
  return (
    <div className="flex items-center justify-between gap-3">
      <div className="flex min-w-0 items-center gap-2.5">
        <TeamCrest team={team} size={24} />
        <span
          className={clsx(
            "truncate text-sm",
            highlight ? "font-semibold text-ink" : "font-medium text-ink-muted group-hover:text-ink",
          )}
        >
          {team?.short_name || team?.name || "TBD"}
        </span>
      </div>
      {hasScore && (
        <span
          className={clsx(
            "font-display text-lg font-bold tabular-nums",
            highlight ? "text-pitch-400" : "text-ink",
          )}
        >
          <AnimatedScore value={score} />
        </span>
      )}
    </div>
  );
}
