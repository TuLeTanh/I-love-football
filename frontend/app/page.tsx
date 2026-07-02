import Link from "next/link";
import Image from "next/image";
import { Trophy, ArrowRight } from "lucide-react";
import { getAllTournaments } from "@/lib/tournaments";

export const revalidate = 0;

export default async function HomePage() {
  const tournaments = await getAllTournaments();

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="mb-8">
        <p className="mb-1 text-xs font-semibold uppercase tracking-[0.2em] text-pitch-500">
          Football Hub
        </p>
        <h1 className="font-display text-4xl font-bold uppercase tracking-wide text-ink sm:text-5xl">
          Pick a tournament
        </h1>
        <p className="mt-2 max-w-xl text-sm text-ink-muted">
          Live scores, standings and fixtures — no clutter, no login, just the football.
        </p>
      </div>

      {tournaments.length === 0 ? (
        <div className="rounded-xl border border-dashed border-border px-6 py-16 text-center">
          <p className="text-sm text-ink-faint">
            No tournament data yet. Make sure the backend is running and synced
            (<code className="rounded bg-bg-hover px-1.5 py-0.5 text-xs">POST /sync/WC</code>).
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {tournaments.map((t) => (
            <Link
              key={t.id}
              href={`/${t.slug}`}
              className="group relative overflow-hidden rounded-2xl border border-border-subtle bg-bg-surface p-6 transition-all duration-200 hover:-translate-y-1 hover:border-pitch-500/40 hover:shadow-glow"
            >
              <div className="absolute -right-6 -top-6 h-28 w-28 rounded-full bg-pitch-500/10 blur-2xl transition-opacity group-hover:opacity-80" />
              <div className="relative flex items-center gap-3">
                {t.logo ? (
                  <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-bg-hover">
                    <Image src={t.logo} alt={t.name} width={30} height={30} className="object-contain" unoptimized />
                  </div>
                ) : (
                  <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-bg-hover text-pitch-500">
                    <Trophy size={22} />
                  </div>
                )}
                <div className="min-w-0">
                  <h2 className="truncate font-display text-xl font-bold uppercase tracking-wide text-ink">
                    {t.name}
                  </h2>
                  {t.country && <p className="text-xs text-ink-faint">{t.country}</p>}
                </div>
              </div>

              <div className="relative mt-5 flex items-center justify-between">
                <span className="text-[11px] font-semibold uppercase tracking-wider text-ink-faint">
                  {t.season ? `${t.season} Season` : t.type}
                </span>
                <span className="flex items-center gap-1 text-sm font-semibold text-pitch-500 opacity-0 transition-opacity group-hover:opacity-100">
                  View <ArrowRight size={14} />
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
