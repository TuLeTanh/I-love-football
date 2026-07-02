"use client";

import { useTournament } from "@/lib/tournament-context";
import { useTournamentStats } from "@/hooks/useStats";
import StatsLeaderboard from "@/components/stats/StatsLeaderboard";

export default function StatsPage() {
  const tournament = useTournament();
  const { data, isLoading, isError } = useTournamentStats(tournament.id);

  if (isLoading) {
    return (
      <div className="space-y-3">
        {Array.from({ length: 6 }).map((_, i) => (
          <div key={i} className="h-11 animate-pulse rounded-lg border border-border-subtle bg-bg-surface" />
        ))}
      </div>
    );
  }

  if (isError || !data) {
    return (
      <p className="rounded-xl border border-border-subtle bg-bg-surface px-4 py-8 text-center text-sm text-ink-faint">
        Couldn&apos;t load stats.
      </p>
    );
  }

  if (data.matches_counted === 0) {
    return (
      <div className="rounded-xl border border-dashed border-border px-6 py-16 text-center">
        <p className="text-sm text-ink-faint">
          Stats will appear here once the first matches finish for {tournament.name}.
        </p>
      </div>
    );
  }

  return (
    <StatsLeaderboard
      data={{
        top_scorers: data.top_scorers,
        top_assists: data.top_assists,
        clean_sheets: data.clean_sheets,
        most_cards: data.most_cards,
      }}
    />
  );
}
