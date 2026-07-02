"use client";

import Link from "next/link";
import clsx from "clsx";
import type { KnockoutSlot, Match } from "@/types";
import TeamCrest from "@/components/ui/TeamCrest";
import AnimatedScore from "@/components/ui/AnimatedScore";

interface Props {
  match?: Match;
  slot?: KnockoutSlot;
  roundLabel?: string;
  className?: string;
}

export default function BracketMatchCard({ match, slot, roundLabel, className }: Props) {
  return (
    <div className={clsx(className ? className : "w-56 shrink-0")}>
      {roundLabel && (
        <p className="mb-1 truncate text-[10px] font-semibold uppercase tracking-wider text-ink-faint">
          {roundLabel}
        </p>
      )}
      {match ? <RealMatchCard match={match} /> : <ProjectedSlotCard slot={slot} />}
    </div>
  );
}

function RealMatchCard({ match }: { match: Match }) {
  const isLive = match.status === "LIVE" || match.status === "HALFTIME";
  const hasScore = match.score_home !== null && match.score_away !== null;
  const homeWon = match.winner === "HOME_TEAM";
  const awayWon = match.winner === "AWAY_TEAM";

  return (
    <Link
      href={`/match/${match.id}`}
      className={clsx(
        "block rounded-lg border bg-bg-surface px-3 py-2 shadow-card transition-colors",
        "hover:border-pitch-500/40 hover:bg-bg-raised",
        isLive ? "border-live/25" : "border-border-subtle",
      )}
    >
      <TeamLine team={match.home_team} score={match.score_home} hasScore={hasScore} highlight={homeWon} />
      <TeamLine team={match.away_team} score={match.score_away} hasScore={hasScore} highlight={awayWon} />
      {isLive && (
        <div className="mt-1.5 flex items-center gap-1.5 border-t border-border-subtle pt-1.5 text-[10px] font-semibold text-live">
          <span className="h-1.5 w-1.5 rounded-full bg-live animate-pulse-live" />
          {match.minute ? `${match.minute}'` : "LIVE"}
        </div>
      )}
    </Link>
  );
}

function TeamLine({
  team,
  score,
  hasScore,
  highlight,
}: {
  team: Match["home_team"];
  score: number | null;
  hasScore: boolean;
  highlight: boolean;
}) {
  return (
    <div className="flex items-center justify-between gap-2 py-0.5">
      <div className="flex min-w-0 items-center gap-2">
        <TeamCrest team={team} size={18} />
        <span
          className={clsx(
            "truncate text-[13px]",
            highlight ? "font-semibold text-ink" : "font-medium text-ink-muted",
          )}
        >
          {team?.short_name || team?.name || "TBD"}
        </span>
      </div>
      {hasScore && (
        <span className={clsx("text-sm font-bold tabular-nums", highlight ? "text-pitch-400" : "text-ink")}>
          <AnimatedScore value={score} />
        </span>
      )}
    </div>
  );
}

function ProjectedSlotCard({ slot }: { slot: KnockoutSlot | undefined }) {
  return (
    <div className="rounded-lg border border-dashed border-border px-3 py-2">
      <p className="truncate py-0.5 text-[13px] font-medium text-ink-faint">{slot?.home_label ?? "TBD"}</p>
      <p className="truncate py-0.5 text-[13px] font-medium text-ink-faint">{slot?.away_label ?? "TBD"}</p>
    </div>
  );
}
