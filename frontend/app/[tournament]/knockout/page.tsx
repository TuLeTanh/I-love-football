"use client";

import { Info } from "lucide-react";
import { useTournament } from "@/lib/tournament-context";
import { useKnockout } from "@/hooks/useMatches";
import BracketDesktop from "@/components/knockout/BracketDesktop";
import BracketMobile from "@/components/knockout/BracketMobile";

export default function KnockoutPage() {
  const tournament = useTournament();
  const { data, isLoading, isError } = useKnockout(tournament.id);

  if (isLoading) {
    return (
      <div className="flex gap-8 overflow-hidden">
        {Array.from({ length: 3 }).map((_, i) => (
          <div key={i} className="h-40 w-56 shrink-0 animate-pulse rounded-lg border border-border-subtle bg-bg-surface" />
        ))}
      </div>
    );
  }

  if (isError) {
    return (
      <p className="rounded-xl border border-border-subtle bg-bg-surface px-4 py-8 text-center text-sm text-ink-faint">
        Couldn&apos;t load the knockout bracket.
      </p>
    );
  }

  if (!data || data.rounds.length === 0) {
    return (
      <div className="rounded-xl border border-dashed border-border px-6 py-16 text-center">
        <p className="text-sm text-ink-faint">
          Knockout bracket isn&apos;t available yet — check back once group standings take shape.
        </p>
      </div>
    );
  }

  return (
    <div>
      {data.is_projected && (
        <div className="mb-5 flex items-start gap-2 rounded-lg border border-border-subtle bg-bg-surface px-3.5 py-2.5 text-xs text-ink-faint">
          <Info size={14} className="mt-0.5 shrink-0 text-pitch-500" />
          <span>
            Projected bracket based on current group standings — not the official draw. It updates
            automatically once real knockout fixtures are confirmed.
          </span>
        </div>
      )}

      <div className="hidden lg:block">
        <BracketDesktop rounds={data.rounds} />
      </div>
      <div className="lg:hidden">
        <BracketMobile rounds={data.rounds} />
      </div>
    </div>
  );
}
