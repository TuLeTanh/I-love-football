"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { ArrowLeft, MapPin, Users, UserCheck } from "lucide-react";
import clsx from "clsx";
import { useMatchDetail } from "@/hooks/useMatches";
import TeamCrest from "@/components/ui/TeamCrest";
import StatusBadge from "@/components/ui/StatusBadge";
import AnimatedScore from "@/components/ui/AnimatedScore";
import MatchTimelineTab from "@/components/match/MatchTimelineTab";
import MatchStatsTab from "@/components/match/MatchStatsTab";
import MatchLineupsTab from "@/components/match/MatchLineupsTab";

const TABS = ["Overview", "Timeline", "Stats", "Lineups"] as const;
type Tab = (typeof TABS)[number];

export default function MatchDetailPage() {
  const params = useParams<{ matchId: string }>();
  const router = useRouter();
  const matchId = Number(params.matchId);
  const { data: match, isLoading, isError } = useMatchDetail(matchId);
  const [tab, setTab] = useState<Tab>("Overview");

  if (isLoading) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6">
        <div className="h-40 animate-pulse rounded-2xl border border-border-subtle bg-bg-surface" />
      </div>
    );
  }

  if (isError || !match) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-16 text-center sm:px-6">
        <p className="text-sm text-ink-faint">Match not found.</p>
        <button
          onClick={() => router.back()}
          className="mt-4 inline-flex items-center gap-1.5 text-sm font-semibold text-pitch-500 hover:underline"
        >
          <ArrowLeft size={14} /> Go back
        </button>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-4xl px-4 py-6 sm:px-6">
      <button
        onClick={() => router.back()}
        className="mb-5 inline-flex items-center gap-1.5 text-sm font-medium text-ink-faint transition-colors hover:text-ink"
      >
        <ArrowLeft size={14} /> Back
      </button>

      {/* Score header */}
      <div className="relative overflow-hidden rounded-2xl border border-border-subtle bg-bg-surface p-6 sm:p-8">
        <div className="absolute inset-0 bg-gradient-to-br from-pitch-700/15 via-transparent to-transparent" />
        <div className="relative flex items-center justify-between gap-2">
          {/* Home team */}
          <div className="flex flex-1 flex-col items-center gap-3 text-center">
            <TeamCrest team={match.home_team} size={52} />
            <span className="font-display text-base font-semibold leading-tight text-ink sm:text-lg">
              {match.home_team?.name || "TBD"}
            </span>
          </div>

          {/* Score */}
          <div className="flex shrink-0 flex-col items-center gap-2 px-2">
            <StatusBadge match={match} />
            <div className="font-display text-4xl font-bold tabular-nums text-ink sm:text-5xl">
              <AnimatedScore value={match.score_home} /> : <AnimatedScore value={match.score_away} />
            </div>
            {match.halftime_score_home !== null && match.halftime_score_away !== null && (
              <span className="text-xs text-ink-faint">
                HT {match.halftime_score_home}–{match.halftime_score_away}
              </span>
            )}
            {match.minute && (match.status === "LIVE" || match.status === "HALFTIME") && (
              <span className="text-sm font-semibold text-live">{match.minute}&apos;</span>
            )}
          </div>

          {/* Away team */}
          <div className="flex flex-1 flex-col items-center gap-3 text-center">
            <TeamCrest team={match.away_team} size={52} />
            <span className="font-display text-base font-semibold leading-tight text-ink sm:text-lg">
              {match.away_team?.name || "TBD"}
            </span>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="mt-6 flex gap-1 overflow-x-auto border-b border-border-subtle">
        {TABS.map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={clsx(
              "relative shrink-0 px-4 py-3 text-sm font-semibold transition-colors",
              tab === t ? "text-ink" : "text-ink-faint hover:text-ink-muted",
            )}
          >
            {t}
            {tab === t && (
              <span className="absolute inset-x-3 -bottom-px h-0.5 rounded-full bg-pitch-500" />
            )}
          </button>
        ))}
      </div>

      <div className="py-6">
        {tab === "Overview" && <OverviewTab match={match} />}
        {tab === "Timeline" && <MatchTimelineTab match={match} />}
        {tab === "Stats" && <MatchStatsTab match={match} />}
        {tab === "Lineups" && <MatchLineupsTab match={match} />}
      </div>
    </div>
  );
}

function OverviewTab({
  match,
}: {
  match: NonNullable<ReturnType<typeof useMatchDetail>["data"]>;
}) {
  const rows = [
    { icon: MapPin, label: "Venue", value: match.venue },
    { icon: UserCheck, label: "Referee", value: match.referee },
    { icon: Users, label: "Attendance", value: match.attendance?.toLocaleString() },
  ].filter((r) => r.value);

  const metaRows = [
    match.stage && { label: "Stage", value: match.stage.replace(/_/g, " ") },
    match.group && { label: "Group", value: match.group },
    match.matchday && { label: "Matchday", value: String(match.matchday) },
  ].filter(Boolean) as Array<{ label: string; value: string }>;

  return (
    <div className="space-y-4">
      {rows.length > 0 && (
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          {rows.map((r) => (
            <div
              key={r.label}
              className="rounded-xl border border-border-subtle bg-bg-surface px-4 py-3.5"
            >
              <div className="mb-1.5 flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-ink-faint">
                <r.icon size={12} />
                {r.label}
              </div>
              <p className="truncate text-sm font-medium text-ink">{r.value}</p>
            </div>
          ))}
        </div>
      )}

      {metaRows.length > 0 && (
        <div className="rounded-xl border border-border-subtle bg-bg-surface px-4 py-3">
          <div className="flex flex-wrap gap-x-6 gap-y-2">
            {metaRows.map((r) => (
              <div key={r.label}>
                <span className="text-[11px] font-semibold uppercase tracking-wider text-ink-faint">
                  {r.label}:{" "}
                </span>
                <span className="text-sm font-medium text-ink">{r.value}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {rows.length === 0 && metaRows.length === 0 && (
        <p className="text-sm text-ink-faint">No additional match info available.</p>
      )}
    </div>
  );
}
