"use client";

import { Newspaper } from "lucide-react";
import { useTournament } from "@/lib/tournament-context";
import { useNews } from "@/hooks/useNews";
import NewsCard from "@/components/media/NewsCard";

export default function MediaPage() {
  const tournament = useTournament();
  const { data, isLoading, isError } = useNews(tournament.id);

  if (isLoading) {
    return (
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {Array.from({ length: 6 }).map((_, i) => (
          <div key={i} className="aspect-[4/5] animate-pulse rounded-xl border border-border-subtle bg-bg-surface" />
        ))}
      </div>
    );
  }

  if (isError) {
    return (
      <p className="rounded-xl border border-border-subtle bg-bg-surface px-4 py-8 text-center text-sm text-ink-faint">
        Couldn&apos;t load news right now.
      </p>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-border px-6 py-20 text-center">
        <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-bg-hover text-pitch-500">
          <Newspaper size={22} />
        </div>
        <p className="text-sm text-ink-faint">No news found for {tournament.name} right now.</p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {data.map((item, i) => (
        <NewsCard key={`${item.url}-${i}`} item={item} />
      ))}
    </div>
  );
}
