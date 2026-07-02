"use client";

import { useMemo, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Search, ChevronDown } from "lucide-react";
import type { Tournament } from "@/types";
import { useClickOutside } from "@/hooks/useClickOutside";

export default function SearchBar({ tournaments }: { tournaments: Tournament[] }) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const ref = useRef<HTMLDivElement>(null);
  const router = useRouter();
  useClickOutside(ref, () => setOpen(false));

  const filtered = useMemo(
    () => tournaments.filter((t) => t.name.toLowerCase().includes(query.toLowerCase())),
    [tournaments, query],
  );

  return (
    <div ref={ref} className="relative w-full max-w-sm">
      <div
        className="flex items-center gap-2 rounded-lg border border-border bg-bg-surface px-3 py-2 transition-colors focus-within:border-pitch-500/60 focus-within:ring-1 focus-within:ring-pitch-500/30"
        onClick={() => setOpen(true)}
      >
        <Search size={16} className="shrink-0 text-ink-faint" />
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onFocus={() => setOpen(true)}
          placeholder="Search tournament, team..."
          className="w-full bg-transparent text-sm text-ink placeholder:text-ink-faint focus:outline-none"
        />
        <ChevronDown size={14} className={`shrink-0 text-ink-faint transition-transform ${open ? "rotate-180" : ""}`} />
      </div>

      {open && (
        <div className="absolute right-0 z-50 mt-2 w-72 overflow-hidden rounded-lg border border-border bg-bg-raised shadow-card animate-rise">
          <p className="border-b border-border-subtle px-3 py-2 text-[11px] font-semibold uppercase tracking-wider text-ink-faint">
            Tournaments
          </p>
          {filtered.length === 0 && (
            <p className="px-3 py-4 text-sm text-ink-muted">No tournament found.</p>
          )}
          <ul className="max-h-72 overflow-y-auto py-1">
            {filtered.map((t) => (
              <li key={t.id}>
                <Link
                  href={`/${t.slug}`}
                  onClick={() => {
                    setOpen(false);
                    setQuery("");
                  }}
                  className="flex items-center justify-between px-3 py-2 text-sm text-ink-muted transition-colors hover:bg-bg-hover hover:text-ink"
                >
                  <span>{t.name}</span>
                  <span className="text-[10px] font-medium uppercase text-ink-faint">{t.provider_code}</span>
                </Link>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
