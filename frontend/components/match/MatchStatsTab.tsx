"use client";

import type { Match, MatchStats } from "@/types";
import { useMatchStats } from "@/hooks/useMatches";

interface Props {
  match: Match;
}

interface StatRowProps {
  label: string;
  home: number | string;
  away: number | string;
  /** Nếu true, render progress bar theo tỉ lệ. home + away nên = 100. */
  isPossession?: boolean;
  /** Dùng để tô màu bar. undefined = neutral */
  homeVal?: number;
  awayVal?: number;
}

function StatBar({
  homeVal,
  awayVal,
}: {
  homeVal: number;
  awayVal: number;
}) {
  const total = homeVal + awayVal;
  if (total === 0) return null;
  const homePct = Math.round((homeVal / total) * 100);
  const awayPct = 100 - homePct;
  return (
    <div className="flex h-1 overflow-hidden rounded-full bg-bg-hover">
      <div
        className="h-full rounded-l-full bg-pitch-500 transition-all duration-500"
        style={{ width: `${homePct}%` }}
      />
      <div
        className="h-full rounded-r-full bg-bg-raised transition-all duration-500"
        style={{ width: `${awayPct}%` }}
      />
    </div>
  );
}

function StatRow({ label, home, away, homeVal, awayVal }: StatRowProps) {
  const hNum = homeVal ?? (typeof home === "number" ? home : 0);
  const aNum = awayVal ?? (typeof away === "number" ? away : 0);
  const homeWins = hNum > aNum;
  const awayWins = aNum > hNum;

  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between text-sm">
        <span className={`font-semibold tabular-nums ${homeWins ? "text-pitch-400" : "text-ink"}`}>
          {home}
        </span>
        <span className="text-[11px] font-semibold uppercase tracking-wider text-ink-faint">
          {label}
        </span>
        <span className={`font-semibold tabular-nums ${awayWins ? "text-pitch-400" : "text-ink"}`}>
          {away}
        </span>
      </div>
      <StatBar homeVal={hNum} awayVal={aNum} />
    </div>
  );
}

function PossessionBubble({ stats }: { stats: MatchStats }) {
  const h = stats.possession_home;
  const a = stats.possession_away;
  return (
    <div className="mb-6 overflow-hidden rounded-xl border border-border-subtle bg-bg-surface p-4">
      <p className="mb-3 text-center text-[11px] font-bold uppercase tracking-wider text-ink-faint">
        Possession
      </p>
      <div className="flex items-center gap-3">
        <span className="w-8 text-right font-display text-xl font-bold text-pitch-400">
          {h}%
        </span>
        <div className="flex h-2 flex-1 overflow-hidden rounded-full">
          <div
            className="h-full bg-pitch-500 transition-all duration-700"
            style={{ width: `${h}%` }}
          />
          <div
            className="h-full bg-bg-hover transition-all duration-700"
            style={{ width: `${a}%` }}
          />
        </div>
        <span className="w-8 font-display text-xl font-bold text-ink">
          {a}%
        </span>
      </div>
    </div>
  );
}

function StatsBlock({ title, rows }: { title: string; rows: StatRowProps[] }) {
  return (
    <div className="rounded-xl border border-border-subtle bg-bg-surface p-4">
      <p className="mb-4 text-[11px] font-bold uppercase tracking-wider text-ink-faint">{title}</p>
      <div className="space-y-4">
        {rows.map((r) => (
          <StatRow key={r.label} {...r} />
        ))}
      </div>
    </div>
  );
}

export default function MatchStatsTab({ match }: Props) {
  const { data: stats, isLoading, isError } = useMatchStats(match.id);

  if (match.status === "SCHEDULED") {
    return (
      <div className="rounded-xl border border-dashed border-border px-6 py-12 text-center">
        <p className="text-sm text-ink-faint">Stats available once the match kicks off.</p>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="space-y-3">
        {[1, 2, 3].map((i) => (
          <div key={i} className="h-32 animate-pulse rounded-xl bg-bg-surface" />
        ))}
      </div>
    );
  }

  if (isError || !stats) {
    return (
      <p className="text-center text-sm text-ink-faint">Could not load stats.</p>
    );
  }

  return (
    <div className="space-y-4">
      {/* Team label header */}
      <div className="flex justify-between px-1 text-[11px] font-bold uppercase tracking-wider text-ink-faint">
        <span>{match.home_team?.short_name ?? "Home"}</span>
        <span>{match.away_team?.short_name ?? "Away"}</span>
      </div>

      <PossessionBubble stats={stats} />

      <StatsBlock
        title="Shots"
        rows={[
          { label: "Total", home: stats.shots_home, away: stats.shots_away },
          { label: "On Target", home: stats.shots_on_target_home, away: stats.shots_on_target_away },
          { label: "xG", home: stats.xg_home.toFixed(2), away: stats.xg_away.toFixed(2),
            homeVal: stats.xg_home, awayVal: stats.xg_away },
        ]}
      />

      <StatsBlock
        title="Discipline"
        rows={[
          { label: "Fouls", home: stats.fouls_home, away: stats.fouls_away },
          { label: "Yellow Cards", home: stats.yellow_cards_home, away: stats.yellow_cards_away },
          { label: "Red Cards", home: stats.red_cards_home, away: stats.red_cards_away },
          { label: "Offsides", home: stats.offsides_home, away: stats.offsides_away },
        ]}
      />

      <StatsBlock
        title="Set Pieces"
        rows={[
          { label: "Corners", home: stats.corners_home, away: stats.corners_away },
        ]}
      />
    </div>
  );
}
