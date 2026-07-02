"use client";

import { useState } from "react";
import { useTournament } from "@/lib/tournament-context";
import { useStandings } from "@/hooks/useStandings";
import GroupTabs from "@/components/standings/GroupTabs";
import StandingsTable from "@/components/standings/StandingsTable";

export default function StandingsPage() {
  const tournament = useTournament();
  const { data, isLoading, isError } = useStandings(tournament.id);
  const [active, setActive] = useState(0);

  if (isLoading) {
    return (
      <div className="space-y-3">
        {Array.from({ length: 6 }).map((_, i) => (
          <div key={i} className="h-11 animate-pulse rounded-lg border border-border-subtle bg-bg-surface" />
        ))}
      </div>
    );
  }

  if (isError) {
    return (
      <p className="rounded-xl border border-border-subtle bg-bg-surface px-4 py-8 text-center text-sm text-ink-faint">
        Couldn&apos;t load standings.
      </p>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="rounded-xl border border-dashed border-border px-6 py-16 text-center">
        <p className="text-sm text-ink-faint">No standings available for this tournament yet.</p>
      </div>
    );
  }

  const group = data[Math.min(active, data.length - 1)];

  return (
    <div>
      <GroupTabs groups={data} active={active} onChange={setActive} />
      <StandingsTable rows={group.rows} />
    </div>
  );
}
