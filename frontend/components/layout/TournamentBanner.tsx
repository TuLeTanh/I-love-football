import type { TournamentDetail } from "@/types";
import Image from "next/image";
import { Radio, Trophy, Calendar } from "lucide-react";

export default function TournamentBanner({
  tournament,
  liveCount,
}: {
  tournament: TournamentDetail;
  liveCount: number;
}) {
  return (
    <section className="relative overflow-hidden border-b border-border-subtle">
      <div className="absolute inset-0 bg-gradient-to-br from-pitch-700/25 via-bg to-bg" />
      <div
        className="absolute inset-0 opacity-[0.07]"
        style={{
          backgroundImage:
            "repeating-linear-gradient(135deg, #fff 0px, #fff 1px, transparent 1px, transparent 28px)",
        }}
      />
      <div className="relative mx-auto max-w-7xl px-4 py-8 sm:px-6 sm:py-10 lg:px-8">
        <div className="flex flex-col items-start gap-5 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-4">
            {tournament.logo ? (
              <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-xl bg-bg-surface ring-1 ring-border sm:h-16 sm:w-16">
                <Image
                  src={tournament.logo}
                  alt={tournament.name}
                  width={40}
                  height={40}
                  className="object-contain"
                  unoptimized
                />
              </div>
            ) : (
              <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-xl bg-bg-surface text-pitch-500 ring-1 ring-border sm:h-16 sm:w-16">
                <Trophy size={26} />
              </div>
            )}
            <div>
              <div className="mb-1.5 flex items-center gap-2">
                {liveCount > 0 && (
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-live-dim px-2.5 py-0.5 text-[11px] font-bold tracking-wide text-live">
                    <Radio size={11} className="animate-pulse-live" />
                    {liveCount} LIVE
                  </span>
                )}
                {tournament.season && (
                  <span className="text-[11px] font-semibold uppercase tracking-wider text-ink-faint">
                    {tournament.season} Season
                  </span>
                )}
              </div>
              <h1 className="font-display text-3xl font-bold uppercase leading-none tracking-wide text-ink sm:text-4xl">
                {tournament.name}
              </h1>
            </div>
          </div>

          <div className="flex gap-6 sm:gap-8">
            <Stat label="Teams" value={tournament.team_count} />
            <Stat label="Matches" value={tournament.match_count} />
          </div>
        </div>

        {(tournament.start_date || tournament.end_date) && (
          <p className="mt-4 flex items-center gap-1.5 text-xs text-ink-faint">
            <Calendar size={13} />
            {tournament.start_date} — {tournament.end_date}
          </p>
        )}
      </div>
    </section>
  );
}

function Stat({ label, value }: { label: string; value: number }) {
  return (
    <div className="text-right">
      <p className="font-display text-2xl font-bold tabular-nums text-ink sm:text-3xl">{value}</p>
      <p className="text-[11px] font-medium uppercase tracking-wider text-ink-faint">{label}</p>
    </div>
  );
}
