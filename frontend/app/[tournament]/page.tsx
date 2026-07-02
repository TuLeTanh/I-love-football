"use client";

import { useTournament } from "@/lib/tournament-context";
import { useLiveMatches, useUpcomingMatches, useFinishedMatches } from "@/hooks/useMatches";
import MatchSection from "@/components/match/MatchSection";

export default function OverviewPage() {
  const tournament = useTournament();

  const live = useLiveMatches(tournament.id);
  const upcoming = useUpcomingMatches(tournament.id);
  const finished = useFinishedMatches(tournament.id);

  const nothingAtAll =
    !live.isLoading &&
    !upcoming.isLoading &&
    !finished.isLoading &&
    (live.data?.length ?? 0) === 0 &&
    (upcoming.data?.length ?? 0) === 0 &&
    (finished.data?.length ?? 0) === 0;

  return (
    <div className="space-y-8">
      <MatchSection
        title="Live"
        icon="live"
        matches={live.data}
        isLoading={live.isLoading}
        isError={live.isError}
        emptyText="No live matches right now."
      />
      <MatchSection
        title="Upcoming"
        icon="upcoming"
        matches={upcoming.data}
        isLoading={upcoming.isLoading}
        isError={upcoming.isError}
        emptyText="No upcoming fixtures scheduled."
      />
      <MatchSection
        title="Finished"
        icon="finished"
        matches={finished.data}
        isLoading={finished.isLoading}
        isError={finished.isError}
        emptyText="No finished matches yet."
      />

      {nothingAtAll && (
        <div className="rounded-xl border border-dashed border-border px-6 py-16 text-center">
          <p className="text-sm text-ink-faint">
            No match data for this tournament yet. Trigger a sync on the backend
            (<code className="rounded bg-bg-hover px-1.5 py-0.5 text-xs">POST /sync/{tournament.provider_code}</code>) to populate fixtures.
          </p>
        </div>
      )}
    </div>
  );
}
